import time

import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter
from domotica_interfaces.msg import EstadoCasa
from domotica_interfaces.srv import ControlDispositivo


class Controlador(Node):

    def __init__(self):
        super().__init__('controlador_nodo')

        # Parametros de las reglas de automatizacion
        self.declare_parameter('temp_min', Parameter.Type.DOUBLE)
        self.declare_parameter('temp_max', Parameter.Type.DOUBLE)
        self.declare_parameter('lux_min', Parameter.Type.DOUBLE)

        # Estados confirmados por los actuadores
        self.dispositivos = {
            'luz': False,
            'calefaccion': False,
            'alarma': False
        }

        # Estados deseados segun las reglas
        self.deseados = self.dispositivos.copy()

        # Peticiones pendientes de respuesta
        self.pendientes = {}

        self.aviso_activo = False
        self.aviso_servicio = False
        self.ultimo_estado = None
        self.timeout_servicio = 2.0

        # Cliente del servicio
        self.cliente = self.create_client(
            ControlDispositivo,
            'controlar_dispositivo'
        )

        # Suscripcion al estado de la vivienda
        self.sub = self.create_subscription(
            EstadoCasa,
            'estado_casa_topic',
            self.recibir_estado,
            10
        )

        # Comprobacion periodica de respuestas y reintentos
        self.timer = self.create_timer(
            0.5,
            self.procesar_servicio
        )

        self.get_logger().info(
            'Controlador iniciado. Esperando estado de la casa.'
        )

    def cambiar_estado(self, dispositivo, encender):
        self.deseados[dispositivo] = encender

    def procesar_servicio(self):

        # Revisar las peticiones pendientes
        for dispositivo, datos in list(self.pendientes.items()):

            futuro, encender, inicio = datos

            if futuro.done():

                del self.pendientes[dispositivo]

                try:
                    respuesta = futuro.result()

                    if respuesta.exito:

                        self.dispositivos[dispositivo] = encender

                        self.get_logger().info(
                            f'SERVICIO OK: {respuesta.estado}'
                        )

                    else:
                        self.get_logger().warning(
                            f'SERVICIO ERROR: {respuesta.estado}'
                        )

                except Exception as error:

                    self.dispositivos[dispositivo] = None

                    self.get_logger().warning(
                        f'Error de servicio: {error}'
                    )

            elif time.monotonic() - inicio >= self.timeout_servicio:

                self.cliente.remove_pending_request(futuro)
                futuro.cancel()

                del self.pendientes[dispositivo]

                # El estado real no se ha podido confirmar
                self.dispositivos[dispositivo] = None

                self.get_logger().warning(
                    f'Tiempo de espera agotado: {dispositivo}'
                )

        self.comprobar_energia()

        # Identificar los dispositivos que necesitan una accion
        cambios = [
            dispositivo
            for dispositivo, encender in self.deseados.items()
            if self.dispositivos[dispositivo] != encender
            and dispositivo not in self.pendientes
        ]

        if not cambios:
            return

        # Comprobar disponibilidad sin bloquear el nodo
        if not self.cliente.service_is_ready():

            if not self.aviso_servicio:
                self.get_logger().warning(
                    'Servicio controlar_dispositivo no disponible. '
                    'Se reintentara automaticamente.'
                )

                self.aviso_servicio = True

            return

        if self.aviso_servicio:
            self.get_logger().info(
                'Servicio controlar_dispositivo recuperado.'
            )

            self.aviso_servicio = False

        # Enviar las acciones de forma asincrona
        for dispositivo in cambios:

            encender = self.deseados[dispositivo]

            peticion = ControlDispositivo.Request()
            peticion.dispositivo = dispositivo
            peticion.encender = encender

            try:
                futuro = self.cliente.call_async(peticion)

                self.pendientes[dispositivo] = (
                    futuro,
                    encender,
                    time.monotonic()
                )

            except Exception as error:

                self.get_logger().warning(
                    f'No se pudo enviar la peticion: {error}'
                )

    def recibir_estado(self, estado):

        self.ultimo_estado = estado

        temp_min = self.get_parameter('temp_min').value
        temp_max = self.get_parameter('temp_max').value
        lux_min = self.get_parameter('lux_min').value

        temperatura = estado.ambiente.temperatura
        presencia = estado.presencia
        abiertos = estado.accesos.abiertos

        # Calefaccion con histeresis
        if not presencia or temperatura > temp_max:

            self.cambiar_estado('calefaccion', False)

        elif temperatura < temp_min:

            self.cambiar_estado('calefaccion', True)

        # Iluminacion
        self.cambiar_estado(
            'luz',
            presencia and estado.ambiente.luminosidad < lux_min
        )

        # Alarma
        self.cambiar_estado(
            'alarma',
            not presencia and bool(abiertos)
        )

        self.comprobar_energia()
        self.procesar_servicio()

    def comprobar_energia(self):

        if self.ultimo_estado is None:
            return

        abiertos = self.ultimo_estado.accesos.abiertos

        # Aviso basado en el estado confirmado de la calefaccion
        aviso = self.dispositivos['calefaccion'] is True and any(
            acceso.lower().startswith('ventana_')
            for acceso in abiertos
        )

        if aviso and not self.aviso_activo:

            self.get_logger().warning(
                'Ahorro energetico: calefaccion encendida '
                'con ventana abierta'
            )

        self.aviso_activo = aviso


def main(args=None):

    rclpy.init(args=args)
    nodo = Controlador()

    try:
        rclpy.spin(nodo)

    except KeyboardInterrupt:
        pass

    finally:
        nodo.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
