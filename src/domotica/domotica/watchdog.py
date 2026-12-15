"""
watchdog_nodo [extra]: vigilante de la comunicación con los sensores.

Suscribe:  /estado_casa_topic (EstadoCasa)
Publica:   /sensores_conectados (std_msgs/Bool), cada segundo
Parámetro: timeout (float, 12.0) segundos sin EstadoCasa para dar los
           sensores por desconectados

Si pasan 'timeout' segundos sin recibir EstadoCasa, avisa (WARN) de que
los sensores no responden; cuando vuelven a llegar datos, informa de que
se ha recuperado la comunicación. Cada aviso se muestra una sola vez.
"""

# librerías
import time
import rclpy

from rclpy.node import Node
# mensaje que contiene el estado completo de la vivienda
from domotica_interfaces.msg import EstadoCasa
# mensaje estándar de ROS 2 que devuelve valores True o False
from std_msgs.msg import Bool

# clase Watchdog que hereda de la clase Node de ROS 2
class Watchdog(Node):
    
    # constructor
    def __init__(self):

        # iniciar el nodo con nombre watchdog_nodo
        super().__init__('watchdog_nodo')

        # variable que indica el tiempo máximo permitido sin recibir información pondremos 12s por dejar un poco de margen 
        self.declare_parameter('timeout', 12.0)
        # guardar el instante inicial para empezar a medir el tiempo
        self.ultimo_mensaje = time.monotonic()
        # estado inicial de la comunicación (None: no se sabe si hay comunicación aun, True: hay comunicación, False: se pierde la comunicación) 
        self.conectado = None
        # se crea un suscriptoe al topic estado_casa_topic. Cuando llega un mensaje de tipo Estado Casa, se ejecura la función recibir_estado
        self.subscriber = self.create_subscription(EstadoCasa, '/estado_casa_topic', self.recibir_estado, 10)
        # también se crea un publisher para informar al sistema sobre el esyado de comunicación con los sensores.
        self.publisher = self.create_publisher(Bool, '/sensores_conectados', 10)
        # temporizador que activa la función comprobar_conexion cada segundo
        self.timer = self.create_timer(1.0, self.comprobar_conexion)
        # mensaje mostrado al iniciar el nodo
        self.get_logger().info('Watchdog iniciado. Esperando sensores...')

    # función que se ejecuta cada vez que el agregador publica un mensaje EstadoCasa
    def recibir_estado(self, msg):
        # primero actualizamos el instante en el que se ha recibido el último mensaje
        self.ultimo_mensaje = time.monotonic()
        # comprobar si la comunicación no está establecida
        if self.conectado is not True:
            self.conectado = True
            # informamos de que se ha establecido o recuperado la información
            self.get_logger().info('Comunicacion con los sensores establecida')
    
    # comprueba periódicamente si llegan mensajes del agregador
    def comprobar_conexion(self):
        # leer el valor actual de timeout
        timeout = self.get_parameter('timeout').value
        # calcular cuanto tiempo ha pasado desde que se recibe el último mensaje EstadoCasa
        tiempo_transcurrido = (time.monotonic() - self.ultimo_mensaje)
        # si el tiempo transcurrido es mayoe que el límite, se ha perdido la conexión
        if tiempo_transcurrido >= timeout:
            # primero se comprueba que no estaba ya desconectado (por no repetir los mensajes a cada segundo)
            if self.conectado is not False:
                # actualizar el estado de conectado
                self.conectado = False
                # aviso de pérdida de conexión
                self.get_logger().warning('Sensores desconectados: No se recibe EstadoCasa')
        # se crea un mensaje booleano que avisa del estado al resto de nodos
        mensaje = Bool()
        # el mensaje es True si la hay comunicación y False si se está esperando el mensaje o si se ha perdido la comunicación
        mensaje.data = self.conectado is True
        # se publica el mensaje en el topic sensores_conectados cada segundo (aun si las comunicación no está establecida)
        self.publisher.publish(mensaje)

# función principal que inicia y ejecuta el nodo
def main(args=None):
    # iniciar comunicación con ROS2
    rclpy.init(args=args)
    # se crea la instancia de la clase
    nodo = Watchdog()
    try:
        # mantener el nodo en funcionamiento 
        rclpy.spin(nodo)
    # si se detiene el programa
    except KeyboardInterrupt:
        pass
    finally:
        # destruir el nodo creado
        nodo.destroy_node()
        # comprobar si ROS2 sigue activo 
        if rclpy.ok():
            rclpy.shutdown()

# llamar a main
if __name__ == '__main__':
    main()
