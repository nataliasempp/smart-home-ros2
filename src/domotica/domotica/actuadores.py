import rclpy
from rclpy.node import Node
from domotica_interfaces.srv import ControlDispositivo

#extra: consultar estado
from domotica_interfaces.srv import ConsultarEstado

class Actuadores(Node):

    def __init__(self):
        super().__init__('actuadores_nodo')
        # Estado inicial de los dispositivos
        self.estados = {
            'luz': False,
            'calefaccion': False,
            'alarma': False
        }

        # Servidor del servicio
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

        # Actualizar el dispositivo si cambia su estado
        if self.estados[dispositivo] != encender:

            self.estados[dispositivo] = encender

            estado = 'ON' if encender else 'OFF'

            self.get_logger().info(
                f'{dispositivo}: {estado}'
            )

        # Devolver el resultado de la operacion
        respuesta.exito = True

        estado = 'ON' if self.estados[dispositivo] else 'OFF'

        respuesta.estado = f'{dispositivo}: {estado}'

        return respuesta


    # extra: funcion que se ejecuta cuando el cliente realiza una peticion al servicio consultar_estado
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