import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool
from domotica_interfaces.msg import Ambiente, Accesos, EstadoCasa


class Agregador(Node):

    def __init__(self):
        super().__init__('agregador_nodo')

        # Almacenamiento de las ultimas lecturas
        self.ambiente = None
        self.presencia = None
        self.accesos = None

        # Publicador del estado completo de la casa
        self.publisher_ = self.create_publisher(
            EstadoCasa, 'estado_casa_topic', 10)

        # Suscripciones a los tres sensores
        self.sub_ambiente = self.create_subscription(
            Ambiente, 'ambiente_topic', self.recibir_ambiente, 10)

        self.sub_presencia = self.create_subscription(
            Bool, 'presencia_topic', self.recibir_presencia, 10)

        self.sub_accesos = self.create_subscription(
            Accesos, 'accesos_topic', self.recibir_accesos, 10)

        self.get_logger().info(
            'Agregador iniciado. Esperando sensores.'
        )

    def recibir_ambiente(self, mensaje):
        self.ambiente = mensaje
        self.comprobar_estado()

    def recibir_presencia(self, mensaje):
        self.presencia = mensaje.data
        self.comprobar_estado()

    def recibir_accesos(self, mensaje):
        self.accesos = mensaje
        self.comprobar_estado()

    def comprobar_estado(self):

        # Comprobar si falta alguna lectura
        if any(dato is None for dato in
               (self.ambiente, self.presencia, self.accesos)):
            return

        # Construir el estado completo de la casa
        estado = EstadoCasa()
        estado.ambiente = self.ambiente
        estado.presencia = self.presencia
        estado.accesos = self.accesos

        # Publicar el estado
        self.publisher_.publish(estado)

        self.get_logger().info(
            f'Estado publicado: {estado.ambiente.temperatura:.1f} C | '
            f'{estado.ambiente.luminosidad:.1f} lux | '
            f'Presencia: {estado.presencia} | '
            f'Accesos: {list(estado.accesos.abiertos)}')

        # Reiniciar las lecturas para el siguiente ciclo
        self.ambiente = None
        self.presencia = None
        self.accesos = None


def main(args=None):
    rclpy.init(args=args)

    nodo = Agregador()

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
