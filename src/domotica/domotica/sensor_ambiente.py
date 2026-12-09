import rclpy
from rclpy.node import Node
from domotica_interfaces.msg import Ambiente


class SensorAmbiente(Node):

    def __init__(self):
        super().__init__('sensor_ambiente_nodo')

        # Parametros configurables del sensor
        self.declare_parameter('habitacion', 'salon')
        self.declare_parameter('temperatura', 17.0)
        self.declare_parameter('luminosidad', 80.0)
        self.declare_parameter('frecuencia', 1.0)

        # Publicador del mensaje Ambiente
        self.publisher_ = self.create_publisher(
            Ambiente,
            'ambiente_topic',
            10
        )

        # Temporizador de publicacion
        frecuencia = self.get_parameter('frecuencia').value

        if frecuencia <= 0:
            raise ValueError('La frecuencia debe ser positiva')

        self.timer = self.create_timer(
            1.0 / frecuencia,
            self.publicar_ambiente
        )

        self.get_logger().info(
            f'Sensor de ambiente iniciado a {frecuencia} Hz'
        )

    def publicar_ambiente(self):

        # Obtener los valores actuales de los parametros
        mensaje = Ambiente()

        mensaje.habitacion = self.get_parameter(
            'habitacion'
        ).value

        mensaje.temperatura = self.get_parameter(
            'temperatura'
        ).value

        mensaje.luminosidad = self.get_parameter(
            'luminosidad'
        ).value

        # Publicar la lectura del sensor
        self.publisher_.publish(mensaje)

        self.get_logger().info(
            f'Habitacion: {mensaje.habitacion} | '
            f'Temperatura: {mensaje.temperatura:.1f} C | '
            f'Luminosidad: {mensaje.luminosidad:.1f} lux'
        )


def main(args=None):
    rclpy.init(args=args)

    nodo = SensorAmbiente()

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
