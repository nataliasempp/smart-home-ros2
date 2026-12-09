import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter
from domotica_interfaces.msg import EstadoCasa


class Controlador(Node):
    def __init__(self):
        super().__init__('controlador_nodo')
        self.declare_parameter('temp_min', Parameter.Type.DOUBLE)
        self.declare_parameter('temp_max', Parameter.Type.DOUBLE)
        self.declare_parameter('lux_min', Parameter.Type.DOUBLE)
        # Estado simulado de los dispositivos, inicialmente apagados.
        self.dispositivos = dict(luz=False, calefaccion=False, alarma=False)
        self.aviso_activo = False
        self.sub = self.create_subscription(
            EstadoCasa, 'estado_casa_topic', self.recibir_estado, 10)
        self.get_logger().info('Controlador iniciado. Esperando estado de la casa.')

    def cambiar_estado(self, dispositivo, encender):
        # Parte 1: solo registrar cambios. Parte 2: llamar al servicio.
        if self.dispositivos[dispositivo] != encender:
            self.dispositivos[dispositivo] = encender
            accion = 'encender' if encender else 'apagar'
            self.get_logger().info(f'ACCION: {accion} {dispositivo}')

    def recibir_estado(self, estado):
        temp_min = self.get_parameter('temp_min').value
        temp_max = self.get_parameter('temp_max').value
        lux_min = self.get_parameter('lux_min').value
        temperatura = estado.ambiente.temperatura
        presencia = estado.presencia
        abiertos = estado.accesos.abiertos

        # Histeresis: entre ambos umbrales se conserva el estado anterior.
        if not presencia or temperatura > temp_max:
            self.cambiar_estado('calefaccion', False)
        elif temperatura < temp_min:
            self.cambiar_estado('calefaccion', True)

        self.cambiar_estado('luz', presencia and estado.ambiente.luminosidad < lux_min)
        self.cambiar_estado('alarma', not presencia and bool(abiertos))

        # Aviso una vez al comenzar cada situacion de desperdicio energetico.
        aviso = self.dispositivos['calefaccion'] and any(
            acceso.lower().startswith('ventana_') for acceso in abiertos)
        if aviso and not self.aviso_activo:
            self.get_logger().warn('Ahorro energetico: calefaccion encendida con ventana abierta')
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
