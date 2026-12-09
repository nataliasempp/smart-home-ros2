import rclpy
from rclpy.node import Node
from domotica_interfaces.msg import Accesos


class SensorAccesos(Node):

    def __init__(self):
        super().__init__('sensor_accesos_nodo')

        # Parametros configurables
        self.declare_parameter('accesos_abiertos', 'ninguno')
        self.declare_parameter('frecuencia', 0.2)

        # Publicador del sensor de accesos
        self.publisher_ = self.create_publisher(
            Accesos,
            'accesos_topic',
            10
        )

        # Configuracion de la frecuencia
        frecuencia = self.get_parameter('frecuencia').value

        if frecuencia <= 0:
            raise ValueError('La frecuencia debe ser positiva')

        self.timer = self.create_timer(
            1.0 / frecuencia,
            self.publicar_accesos
        )

        self.get_logger().info(
            f'Sensor de accesos iniciado a {frecuencia} Hz'
        )

    def publicar_accesos(self):

        # Obtener los accesos abiertos
        valor = self.get_parameter('accesos_abiertos').value

        mensaje = Accesos()

        # Convertir el parametro en una lista de accesos
        if valor.strip().lower() in ('ninguno', ''):
            mensaje.abiertos = []
        else:
            mensaje.abiertos = [
                acceso.strip()
                for acceso in valor.split(',')
                if acceso.strip()
            ]

        # Publicar el mensaje
        self.publisher_.publish(mensaje)

        if mensaje.abiertos:
            self.get_logger().info(
                f'Accesos abiertos: {", ".join(mensaje.abiertos)}'
            )
        else:
            self.get_logger().info(
                'Todas las puertas y ventanas estan cerradas'
            )


def main(args=None):
    rclpy.init(args=args)

    nodo = SensorAccesos()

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
