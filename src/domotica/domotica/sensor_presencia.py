"""
sensor_presencia_nodo: sensor simulado de presencia en la vivienda.

Publica:    presencia_topic (std_msgs/msg/Bool), único mensaje no propio
Parámetros: presencia  (bool,  True) True = hay alguien en casa
            frecuencia (float, 0.5)  Hz de publicación (solo al arrancar)

Para simular entradas y salidas:
    ros2 param set /sensor_presencia_nodo presencia false
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool


class SensorPresencia(Node):
    """Nodo que publica periódicamente si hay alguien en casa."""

    def __init__(self):
        super().__init__('sensor_presencia_nodo')

        # Parámetros configurables
        self.declare_parameter('presencia', True)
        self.declare_parameter('frecuencia', 0.5)

        # Publicador del sensor de presencia
        self.publisher_ = self.create_publisher(
            Bool,
            'presencia_topic',
            10
        )

        # Configuración de la frecuencia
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
        """Callback del temporizador: publica el valor actual de presencia."""

        # Se lee el parámetro en cada publicación para admitir cambios
        # en caliente con 'ros2 param set'
        mensaje = Bool()
        mensaje.data = self.get_parameter('presencia').value

        # Publicar el mensaje
        self.publisher_.publish(mensaje)

        if mensaje.data:
            self.get_logger().info('Presencia: Hay alguien en casa')
        else:
            self.get_logger().info('Presencia: Casa vacia')


def main(args=None):
    # Inicializar ROS 2 y crear el nodo
    rclpy.init(args=args)

    nodo = SensorPresencia()

    try:
        # Mantener el nodo activo atendiendo al temporizador
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        # Ctrl+C: cierre ordenado sin mostrar la traza de la excepción
        pass
    finally:
        # Liberar recursos y cerrar ROS 2 si sigue activo
        nodo.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
