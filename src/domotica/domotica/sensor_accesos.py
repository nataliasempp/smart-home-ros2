"""
sensor_accesos_nodo: sensores simulados de apertura de puertas y ventanas.

Publica:    accesos_topic (domotica_interfaces/msg/Accesos)
Parámetros: accesos_abiertos (str,   'ninguno') lista separada por comas,
                             p. ej. 'ventana_salon,puerta_principal'
            frecuencia       (float, 0.2)       Hz de publicación

Convención de nombres: los accesos que empiezan por 'ventana_' son
ventanas (el controlador los usa para el aviso de ahorro energético).
    ros2 param set /sensor_accesos_nodo accesos_abiertos ventana_salon
    ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno
"""

import rclpy
from rclpy.node import Node
from domotica_interfaces.msg import Accesos


class SensorAccesos(Node):
    """Nodo que publica periódicamente la lista de accesos abiertos."""

    def __init__(self):
        super().__init__('sensor_accesos_nodo')

        # Parámetros configurables
        self.declare_parameter('accesos_abiertos', 'ninguno')
        self.declare_parameter('frecuencia', 0.2)

        # Publicador del sensor de accesos
        self.publisher_ = self.create_publisher(
            Accesos,
            'accesos_topic',
            10
        )

        # Configuración de la frecuencia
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
        """Callback del temporizador: publica los accesos abiertos."""

        # Obtener los accesos abiertos (se lee en cada publicación para
        # admitir cambios en caliente)
        valor = self.get_parameter('accesos_abiertos').value

        mensaje = Accesos()

        # Convertir el parámetro (texto) en la lista string[] del mensaje.
        # 'ninguno' o vacío = lista vacía = todo cerrado (como en el
        # enunciado). Se eliminan espacios y elementos vacíos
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
    # Inicializar ROS 2 y crear el nodo
    rclpy.init(args=args)

    nodo = SensorAccesos()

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
