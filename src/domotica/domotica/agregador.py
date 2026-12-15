"""
agregador_nodo: reune las lecturas de los tres sensores en un EstadoCasa.

Suscribe: ambiente_topic  (Ambiente)
          presencia_topic (std_msgs/Bool)
          accesos_topic   (Accesos)
Publica:  estado_casa_topic (EstadoCasa)

Reglas del enunciado:
  1. Hasta tener un dato de CADA sensor no se publica EstadoCasa.
  2. Si llegan varios mensajes del mismo sensor antes de completar el
     ciclo, se conserva el último (cada callback sobrescribe su variable).
  3. Tras publicar, se descartan las lecturas y el siguiente EstadoCasa
     se construye desde cero.
Con las frecuencias por defecto (1, 0.5 y 0.2 Hz) el ritmo lo marca el
sensor más lento: se publica un EstadoCasa aproximadamente cada 5 s.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool
from domotica_interfaces.msg import Ambiente, Accesos, EstadoCasa


class Agregador(Node):
    """Nodo que sincroniza los sensores y publica el estado de la casa."""

    def __init__(self):
        super().__init__('agregador_nodo')

        # Última lectura recibida de cada sensor en el ciclo actual.
        # None significa "todavía no ha llegado ningún dato de ese sensor"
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

    # Callbacks de los sensores: cada uno guarda (sobrescribiendo) su
    # última lectura -regla 2- y comprueba si ya se puede publicar

    def recibir_ambiente(self, mensaje):
        self.ambiente = mensaje
        self.comprobar_estado()

    def recibir_presencia(self, mensaje):
        # Del Bool solo interesa el valor, que va directo a EstadoCasa
        self.presencia = mensaje.data
        self.comprobar_estado()

    def recibir_accesos(self, mensaje):
        self.accesos = mensaje
        self.comprobar_estado()

    def comprobar_estado(self):
        """Publica EstadoCasa solo si hay datos de los tres sensores."""

        # Regla 1: si falta alguna lectura todavía no se publica.
        # Se compara con None (y no con 'if not dato') porque
        # presencia=False es un dato válido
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

        # Regla 3: reiniciar las lecturas para construir el siguiente
        # EstadoCasa desde cero
        self.ambiente = None
        self.presencia = None
        self.accesos = None


def main(args=None):
    # Inicializar ROS 2 y crear el nodo
    rclpy.init(args=args)

    nodo = Agregador()

    try:
        # Atender los callbacks de los sensores hasta Ctrl+C
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    finally:
        # Liberar recursos y cerrar ROS 2 si sigue activo
        nodo.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
