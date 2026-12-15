"""
controlador_nodo: aplica las reglas de automatización de la vivienda.

Suscribe: estado_casa_topic (EstadoCasa)
Cliente:  controlar_dispositivo (ControlDispositivo), servido por
          actuadores_nodo
Parámetros (sin valor por defecto, se cargan de config/reglas.yaml):
          temp_min (19.0), temp_max (24.0), lux_min (150.0)

Reglas:
  Calefacción: ON si presencia y T < temp_min; OFF si T > temp_max o no
               hay presencia. Entre ambos umbrales mantiene su estado
               (histéresis).
  Luz:         ON si presencia y luminosidad < lux_min; si no, OFF.
  Alarma:      ON si no hay presencia y algun acceso abierto; si no, OFF.
  Ahorro:      WARN si la calefacción está encendida y hay una ventana
               abierta.

Diseno: se separan los estados DESEADOS (lo que dicen las reglas) de los
CONFIRMADOS (lo que los actuadores han aceptado con exito=True). Solo se
llama al servicio cuando ambos difieren, así se actua unicamente cuando
cambia el estado de un dispositivo y no en cada mensaje. Las llamadas
son asíncronas para no bloquear el nodo mientras se espera respuesta.
"""

import time

import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter
from domotica_interfaces.msg import EstadoCasa
from domotica_interfaces.srv import ControlDispositivo


class Controlador(Node):
    """Nodo que decide el estado de los dispositivos y lo ejecuta."""

    def __init__(self):
        super().__init__('controlador_nodo')

        # Parámetros de las reglas de automatizacion. Se declaran solo con
        # su tipo (sin valor por defecto): los umbrales NO estan en el
        # código y deben venir del YAML cargado en el launch
        self.declare_parameter('temp_min', Parameter.Type.DOUBLE)
        self.declare_parameter('temp_max', Parameter.Type.DOUBLE)
        self.declare_parameter('lux_min', Parameter.Type.DOUBLE)

        # Estados confirmados por los actuadores.
        # True = ON, False = OFF, None = desconocido (fallo o timeout).
        # Se parte de todo apagado, igual que actuadores_nodo al arrancar
        self.dispositivos = {
            'luz': False,
            'calefaccion': False,
            'alarma': False
        }

        # Estados deseados según las reglas
        self.deseados = self.dispositivos.copy()

        # Peticiones enviadas y aun sin respuesta:
        # dispositivo -> (futuro, valor pedido, instante de envío)
        self.pendientes = {}

        # Banderas para mostrar cada aviso una sola vez (no en cada ciclo)
        self.aviso_activo = False       # aviso de ahorro energético
        self.aviso_servicio = False     # servicio no disponible

        # Último EstadoCasa recibido (para el aviso de ahorro)
        self.ultimo_estado = None

        # Tiempo máximo (s) de espera de una respuesta del servicio
        self.timeout_servicio = 2.0

        # Cliente del servicio
        self.cliente = self.create_client(
            ControlDispositivo,
            'controlar_dispositivo'
        )

        # Suscripción al estado de la vivienda
        self.sub = self.create_subscription(
            EstadoCasa,
            'estado_casa_topic',
            self.recibir_estado,
            10
        )

        # Cada 0.5 s se revisan las respuestas pendientes, los timeouts y
        # se reintentan las acciones que no se pudieron ejecutar
        self.timer = self.create_timer(
            0.5,
            self.procesar_servicio
        )

        self.get_logger().info(
            'Controlador iniciado. Esperando estado de la casa.'
        )

    def cambiar_estado(self, dispositivo, encender):
        """Registra la decisión de las reglas (no llama al servicio)."""
        self.deseados[dispositivo] = encender

    def procesar_servicio(self):
        """Gestiona las llamadas al servicio controlar_dispositivo.

        1. Procesa las respuestas recibidas y los tiempos agotados.
        2. Calcula qué dispositivos necesitan cambiar (deseado != confirmado).
        3. Si el servicio está disponible, envía las peticiones (asíncronas).
        """

        # 1. Revisar las peticiones pendientes
        for dispositivo, datos in list(self.pendientes.items()):

            futuro, encender, inicio = datos

            if futuro.done():

                del self.pendientes[dispositivo]

                try:
                    respuesta = futuro.result()

                    # Solo se da por ejecutada la acción si exito=True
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

                    # Error en la llamada: estado real desconocido, se
                    # reintentará en el siguiente ciclo
                    self.dispositivos[dispositivo] = None

                    self.get_logger().warning(
                        f'Error de servicio: {error}'
                    )

            # Límite de espera de la respuesta (se usa time.monotonic()
            # porque no le afectan los cambios de hora del sistema)
            elif time.monotonic() - inicio >= self.timeout_servicio:

                # Descartar la petición para no acumularla en el cliente
                self.cliente.remove_pending_request(futuro)
                futuro.cancel()

                del self.pendientes[dispositivo]

                # El estado real no se ha podido confirmar
                self.dispositivos[dispositivo] = None

                self.get_logger().warning(
                    f'Tiempo de espera agotado: {dispositivo}'
                )

        # Una confirmacion nueva de la calefacción puede activar el aviso
        self.comprobar_energia()

        # 2. Dispositivos que necesitan una acción: los que difieren del
        # estado confirmado y no tienen ya una petición en curso (evita
        # enviar ordenes duplicadas)
        cambios = [
            dispositivo
            for dispositivo, encender in self.deseados.items()
            if self.dispositivos[dispositivo] != encender
            and dispositivo not in self.pendientes
        ]

        if not cambios:
            return

        # 3. Comprobar la disponibilidad del servicio SIN bloquear el nodo.
        # Equivale a wait_for_service con límite de tiempo, pero no detiene
        # el callback: si no está, se avisa una vez y se reintenta en el
        # siguiente ciclo del temporizador (cada 0.5 s)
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

        # Enviar las acciones de forma asíncrona: call_async devuelve un
        # futuro que se revisa en el siguiente ciclo (paso 1)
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
        """Callback de estado_casa_topic: aplica las reglas."""

        self.ultimo_estado = estado

        # Los umbrales se leen en cada mensaje, por lo que también se
        # pueden cambiar en caliente con 'ros2 param set'
        temp_min = self.get_parameter('temp_min').value
        temp_max = self.get_parameter('temp_max').value
        lux_min = self.get_parameter('lux_min').value

        temperatura = estado.ambiente.temperatura
        presencia = estado.presencia
        abiertos = estado.accesos.abiertos

        # Calefacción con histéresis: el apagado tiene prioridad; entre
        # temp_min y temp_max no se cambia el estado deseado, para que la
        # calefacción no se encienda y apague continuamente
        if not presencia or temperatura > temp_max:

            self.cambiar_estado('calefaccion', False)

        elif temperatura < temp_min:

            self.cambiar_estado('calefaccion', True)

        # Luz: encendida solo con presencia y poca luz natural
        self.cambiar_estado(
            'luz',
            presencia and estado.ambiente.luminosidad < lux_min
        )

        # Alarma: casa vacía y alguna puerta o ventana abierta. Se
        # desactiva al cerrar todo o al volver a haber presencia
        self.cambiar_estado(
            'alarma',
            not presencia and bool(abiertos)
        )

        # Ejecutar inmediatamente los cambios (sin esperar al temporizador)
        self.comprobar_energia()
        self.procesar_servicio()

    def comprobar_energia(self):
        """Muestra un WARN si la calefacción está ON con una ventana abierta.

        Se usa el estado CONFIRMADO de la calefacción (no el deseado) y el
        aviso solo se emite al pasar de falso a verdadero, no en cada ciclo.
        """

        if self.ultimo_estado is None:
            return

        abiertos = self.ultimo_estado.accesos.abiertos

        # Aviso basado en el estado confirmado de la calefacción. Solo
        # cuentan las ventanas (accesos 'ventana_*'), no las puertas
        aviso =self.dispositivos['calefaccion'] is True and any(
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

    # Inicializar ROS 2 y crear el nodo
    rclpy.init(args=args)
    nodo = Controlador()

    try:
        # Atender suscripción, temporizador y respuestas del servicio
        rclpy.spin(nodo)

    except KeyboardInterrupt:
        pass

    finally:
        nodo.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
