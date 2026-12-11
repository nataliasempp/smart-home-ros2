import rclpy
from rclpy.node import Node
from domotica_interfaces.srv import ControlDispositivo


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

        self.get_logger().info(
            'Actuadores iniciados. Dispositivos apagados.'
        )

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
