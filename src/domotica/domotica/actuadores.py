"""
actuadores_nodo: dispositivos simulados de la casa (Parte 2).

Servicios ofrecidos:
  controlar_dispositivo (ControlDispositivo): enciende o apaga luz,
      calefacción o alarma. Lo usa controlador_nodo.
  consultar_estado (ConsultarEstado) [extra]: devuelve el estado de un
      dispositivo sin modificarlo. Lo usa web_bridge_nodo.

Si el dispositivo pedido no existe, ambos devuelven exito=False y un
mensaje de error. Cada cambio real de estado se muestra por terminal.
"""

import rclpy
from rclpy.node import Node
from domotica_interfaces.srv import ControlDispositivo

#extra: consultar estado
from domotica_interfaces.srv import ConsultarEstado

class Actuadores(Node):
    """Nodo que guarda el estado de los dispositivos y lo expone."""

    def __init__(self):
        super().__init__('actuadores_nodo')
        # Estado actual de cada dispositivo (True = ON). Todos empiezan
        # apagados; solo se admiten estos tres nombres
        self.estados = {
            'luz': False,
            'calefaccion': False,
            'alarma': False
        }

        # Servidor del servicio de control (Parte 2)
        self.servicio = self.create_service(
            ControlDispositivo,
            'controlar_dispositivo',
            self.controlar_dispositivo
        )

        # extra: crear segundo servidor para consultar el estado actual de los actuadores sin modificarlo
        self.servicio_consulta = self.create_service(ConsultarEstado, 'consultar_estado', self.consultar_estado)

        self.get_logger().info(
            'Actuadores iniciados. Dispositivos apagados'
        )

        # extra: informar del nuevo servicio disponible
        self.get_logger().info('Servicio de consulta de dispositivos disponible')

    def controlar_dispositivo(self, peticion, respuesta):
        """Callback de controlar_dispositivo: cambia un dispositivo."""

        dispositivo = peticion.dispositivo
        encender = peticion.encender

        # Comprobar que el dispositivo existe
        if dispositivo not in self.estados:

            respuesta.exito = False
            respuesta.estado = (
                f'Dispositivo desconocido: {dispositivo}'
            )

            self.get_logger().warning(respuesta.estado)

            return respuesta

        # Actualizar el dispositivo y mostrarlo por terminal solo si el
        # estado cambia (una petición repetida no genera un log nuevo)
        if self.estados[dispositivo] != encender:

            self.estados[dispositivo] = encender

            estado = 'ON' if encender else 'OFF'

            self.get_logger().info(
                f'{dispositivo}: {estado}'
            )

        # Devolver el resultado de la operación con el estado final,
        # p. ej. "luz: ON"
        respuesta.exito = True

        estado = 'ON' if self.estados[dispositivo] else 'OFF'

        respuesta.estado = f'{dispositivo}: {estado}'

        return respuesta


    # extra: función que se ejecuta cuando el cliente realiza una petición al servicio consultar_estado
    def consultar_estado(self, peticion, respuesta):
        # recibimos el nombre del dispositivo que se quiere consultar
        dispositivo = peticion.dispositivo
        # Comprobamos si el dispositivo existe
        if dispositivo not in self.estados:
            respuesta.exito = False
            # mensaje de error
            respuesta.estado = (f'Dispositivo desconocido: {dispositivo}')
            # aviso en la terminal de ROS
            self.get_logger().warning(respuesta.estado)
            return respuesta
        # consultar el bool para saber el estado del dispositivo
        estado_actual = self.estados[dispositivo]
        if estado_actual:
            estado = 'ON' 
        else:
            estado = 'OFF'
        # indicamos que la consulta se ha hecho correctamente
        respuesta.exito = True
        # respuesta con el nombre y su estado actual
        respuesta.estado = f'{dispositivo}: {estado}'
        # se registra la consulta en la terminal
        self.get_logger().info(f'Consulta de estado: {respuesta.estado}')
        return respuesta

def main(args=None):
    rclpy.init(args=args)

    nodo = Actuadores()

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