"""
sensor_ambiente_nodo: sensor simulado de temperatura y luminosidad.

Publica:    ambiente_topic (domotica_interfaces/msg/Ambiente)
Parámetros: habitacion  (str,   'salon') nombre de la habitación
            temperatura (float, 17.0)    grados Celsius
            luminosidad (float, 80.0)    lux
            frecuencia  (float, 1.0)     Hz de publicación (solo al arrancar)

Los valores siguen un perfil constante configurable: en cada publicación
se lee el valor actual del parámetro, de modo que se puede forzar una
lectura concreta en caliente, por ejemplo:
    ros2 param set /sensor_ambiente_nodo temperatura 25.0
"""

import rclpy
from rclpy.node import Node
from domotica_interfaces.msg import Ambiente


class SensorAmbiente(Node):
    """Nodo que publica periódicamente la lectura de ambiente."""

    def __init__(self):
        super().__init__('sensor_ambiente_nodo')

        # Parámetros configurables del sensor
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

        # Temporizador de publicación: cada sensor tiene su propia
        # frecuencia, por lo que el agregador recibe los datos desordenados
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
        """Callback del temporizador: construye y publica un Ambiente."""

        # Se leen los parámetros en cada publicación (no se guardan al
        # arrancar) para que los cambios con 'ros2 param set' se apliquen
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
    # Inicializar ROS 2 y crear el nodo
    rclpy.init(args=args)

    nodo = SensorAmbiente()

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
