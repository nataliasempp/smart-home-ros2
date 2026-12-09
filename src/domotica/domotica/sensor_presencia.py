import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool


class SensorPresencia(Node):

    def __init__(self):
        super().__init__('sensor_presencia_nodo')

        # Parametros configurables
        self.declare_parameter('presencia', True)
        self.declare_parameter('frecuencia', 0.5)

        # Publicador del sensor de presencia
        self.publisher_ = self.create_publisher(
            Bool,
            'presencia_topic',
            10
        )

        # Configuracion de la frecuencia
        frecuencia = self.get_parameter('frecuencia').value

        if frecuencia <= 0:
            raise ValueError('La frecuencia debe ser positiva')

        self.timer = self.create_timer(
            1.0 / frecuencia,
            self.publicar_presencia
        )

        self.get_logger().info(
            f'Sensor de presencia iniciado a {frecuencia} Hz'
        )

    def publicar_presencia(self):

        # Obtener el valor actual de presencia
        mensaje = Bool()
        mensaje.data = self.get_parameter('presencia').value

        # Publicar el mensaje
        self.publisher_.publish(mensaje)

        if mensaje.data:
            self.get_logger().info('Presencia: Hay alguien en casa')
        else:
            self.get_logger().info('Presencia: Casa vacia')


def main(args=None):
    rclpy.init(args=args)

    nodo = SensorPresencia()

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
