"""
web_bridge_nodo [extra]: puente entre ROS 2 y el panel web.

Lanza un servidor HTTP en http://localhost:8080 (solo accesible desde la
propia máquina) en un hilo aparte, mientras el nodo ROS 2 sigue activo.

Lectura (GET /api/estado):
  - Suscribe /estado_casa_topic (datos reales de los sensores).
  - Suscribe /sensores_conectados (estado de la conexión, del watchdog).
  - Cada 2 s consulta luz, calefacción y alarma con el servicio
    /consultar_estado de actuadores_nodo.
Escritura (POST /api/sensores):
  - Válida los datos y cambia los parámetros de los tres sensores con su
    servicio estándar set_parameters_atomically (equivale a
    'ros2 param set', y funciona también por red con el ordenador A).

La web no aplica reglas: solo modifica sensores y muestra lo que decide
el controlador.
"""

# librerías
# para web
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
# para ROS
import rclpy
from rclpy.node import Node

# Mensajes y servicios 
from domotica_interfaces.msg import EstadoCasa
from domotica_interfaces.srv import ConsultarEstado
from std_msgs.msg import Bool
# localización de los archivos instalados de la interfaz
from pathlib import Path
from ament_index_python.packages import get_package_share_directory
# servicios y tipos para modificar parámetros de otros nodos
from rcl_interfaces.srv import SetParametersAtomically
from rclpy.parameter import Parameter

class WebBridge(Node):

    def __init__(self):
        # iniciar el nodo
        super().__init__('web_bridge_nodo')
        # diccionario que tiene los últimos datos definidos
        self.datos = {
            'habitacion': None,
            'temperatura': None,
            'luminosidad': None,
            'presencia': None,
            'accesos': [],
            'conectado': None,
            'dispositivos': {
                'luz': None,
                'calefaccion': None,
                'alarma': None
            }
        }
        # proteger los datos que se comparten
        self.lock = threading.Lock()
        # suscribirse al estado completo de la casa
        self.sub_estado = self.create_subscription(EstadoCasa, '/estado_casa_topic', self.recibir_estado, 10)
        # suscribirse al topic del watchdog
        self.sub_watchdog = self.create_subscription(Bool, '/sensores_conectados', self.recibir_conexion, 10)
        # cliente del servicio de consulta
        self.cliente_consulta = self.create_client(ConsultarEstado, '/consultar_estado')
        # almacenar las consultas pendientes
        self.pendientes = {}
        # consultar periódicamente los dispositivos
        self.timer = self.create_timer(2.0, self.consultar_dispositivos)
        # clientes de los servicios de parámetros de los sensores
        self.clientes_parametros = {}
        for sensor in ['ambiente', 'presencia', 'accesos']:
            self.clientes_parametros[sensor] = self.create_client(SetParametersAtomically, f'/sensor_{sensor}_nodo/set_parameters_atomically')
        self.lock_parametros = threading.Lock()
        self.get_logger().info('Nodo WebBridge iniciado.')

    def recibir_estado(self, msg):
        # actualizar los datos con las lecturas reales del agregador
        with self.lock:
            self.datos['habitacion'] = msg.ambiente.habitacion
            self.datos['temperatura'] = msg.ambiente.temperatura
            self.datos['luminosidad'] = msg.ambiente.luminosidad
            self.datos['presencia'] = msg.presencia
            self.datos['accesos'] = list(msg.accesos.abiertos)

    def recibir_conexion(self, msg):
        # recibir el estado de conexión desde el watchdog
        with self.lock:
            self.datos['conectado'] = msg.data

    def consultar_dispositivos(self):
        # si el servicio no está disponible los estados no se conocen
        if not self.cliente_consulta.service_is_ready():
            with self.lock:
                for dispositivo in self.datos['dispositivos']:
                    self.datos['dispositivos'][dispositivo] = None
            return

        # se realiza una consulta por actuador
        for dispositivo in ['luz', 'calefaccion', 'alarma']:
            # sin duplicar consultas pendientes
            if dispositivo in self.pendientes:
                continue

            peticion = ConsultarEstado.Request()
            peticion.dispositivo = dispositivo
            future = self.cliente_consulta.call_async(peticion)
            self.pendientes[dispositivo] = future
            future.add_done_callback(
                lambda f, d=dispositivo:
                self.recibir_dispositivo(f, d)
            )

    def recibir_dispositivo(self, future, dispositivo):
        # procesar la respuesta del servicio de consulta
        try:
            respuesta = future.result()
            with self.lock:
                if respuesta.exito:
                    self.datos['dispositivos'][dispositivo] = (respuesta.estado.endswith(': ON'))
                else:
                    self.datos['dispositivos'][dispositivo] = None
        except Exception as error:
            self.get_logger().warning(str(error))
            with self.lock:
                self.datos['dispositivos'][dispositivo] = None
        finally:
            self.pendientes.pop(dispositivo, None)

    def obtener_datos(self):
        # convertir el diccionario a JSON para enviarlo a la web
        with self.lock:
            return json.dumps(self.datos)

    # función para modificar los parámetros de los sensores
    def modificar_sensores(self, datos):
        # comprobar y convertir los datos recibidos
        temperatura = float(datos['temperatura'])
        luminosidad = float(datos['luminosidad'])
        presencia = datos['presencia']
        accesos = datos['accesos']

        if not 5 <= temperatura <= 35:
            raise ValueError('Temperatura fuera de rango')
        if not 0 <= luminosidad <= 1000:
            raise ValueError('Luminosidad fuera de rango')
        if type(presencia) is not bool:
            raise ValueError('Presencia no valida')
        if not isinstance(accesos, list) or not all(
            acceso in ('puerta_principal', 'ventana_salon')
            for acceso in accesos
        ):
            raise ValueError('Accesos no validos')

        texto_accesos = ','.join(accesos) if accesos else 'ninguno'

        # agrupar parámetros según el nodo al que pertenecen
        parametros = {
            'ambiente': [Parameter('temperatura', value=temperatura),Parameter('luminosidad', value=luminosidad)],
            'presencia': [Parameter('presencia', value=presencia)],
            'accesos': [Parameter('accesos_abiertos', value=texto_accesos)]
        }
        # enviar las peticiones a los tres sensores
        with self.lock_parametros:
            # comprobar que los servicios existen
            for sensor in parametros:
                cliente = self.clientes_parametros[sensor]
                if not cliente.wait_for_service(timeout_sec=0.5):
                    raise RuntimeError(f'Sensor {sensor} no disponible')
            for sensor, valores in parametros.items():
                cliente = self.clientes_parametros[sensor]
                peticion = SetParametersAtomically.Request()
                peticion.parameters = [
                    valor.to_parameter_msg()
                    for valor in valores
                ]

                futuro = cliente.call_async(peticion)
                evento = threading.Event()
                futuro.add_done_callback(lambda f, e=evento: e.set())

                if not evento.wait(timeout=2.0):
                    cliente.remove_pending_request(futuro)
                    futuro.cancel()

                    raise RuntimeError(f'Tiempo de espera agotado: {sensor}')
                respuesta = futuro.result()
                if not respuesta.result.successful:
                    raise RuntimeError(respuesta.result.reason)

# servidor HTTP que conecta el navegador con ROS 2
class ServidorWeb(BaseHTTPRequestHandler):
    def enviar_respuesta(self, contenido, tipo, codigo=200):
        self.send_response(codigo)
        self.send_header('Content-Type', tipo)
        self.send_header('Content-Length', str(len(contenido)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(contenido)

    # convertir la respuesta en JSON
    def enviar_json(self, datos, codigo=200):
        contenido = json.dumps(datos).encode('utf-8')
        self.enviar_respuesta(contenido, 'application/json; charset=utf-8', codigo)
    
    # gestionar las peticiones de lectura del navegador
    def do_GET(self):
        # consultar el estado de la vivienda
        if self.path == '/api/estado':
            contenido = (self.server.nodo.obtener_datos().encode('utf-8'))
            self.enviar_respuesta(contenido, 'application/json; charset=utf-8')
            return
        # archivos de la interfaz disponibles
        archivos = {
            '/': ('index.html', 'text/html'),
            '/index.html': ('index.html', 'text/html'),
            '/style.css': ('style.css', 'text/css'),
            '/app.js': ('app.js', 'application/javascript')
        }
        if self.path not in archivos:
            self.send_error(404)
            return
        nombre, tipo = archivos[self.path]
        # localizamos la carpeta web instalada por setup.py
        carpeta = Path(get_package_share_directory('domotica')) / 'web'
        archivo = carpeta / nombre

        if not archivo.exists():
            self.send_error(404)
            return

        self.enviar_respuesta(archivo.read_bytes(),tipo + '; charset=utf-8')

    # destionar las peticiones de modificación de los sensores.
    def do_POST(self):

        if self.path != '/api/sensores':
            self.send_error(404)
            return
        try:

            longitud = int(self.headers.get('Content-Length', 0))

            if not 0 < longitud <= 4096:
                raise ValueError('Peticion no valida')

            contenido = self.rfile.read(longitud)
            datos = json.loads(contenido)

            # enviar los nuevos parámetros a ROS 2
            self.server.nodo.modificar_sensores(datos)
            self.enviar_json({'exito': True,'mensaje': 'Parametros actualizados'})

        except (ValueError, KeyError, TypeError) as error:
            self.enviar_json({'exito': False,'mensaje': str(error)}, 400)
        except Exception as error:
            self.enviar_json({'exito': False,'mensaje': str(error)}, 503)
    # evitamos mensajes HTTP innecesarios en la terminal
    def log_message(self, format, *args):
        pass

def main(args=None):
    rclpy.init(args=args)
    nodo = WebBridge()

    # crear servidor web en el puerto 8080.
    servidor = ThreadingHTTPServer(('127.0.0.1', 8080), ServidorWeb)
    servidor.nodo = nodo
    hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
    hilo.start()
    nodo.get_logger().info('Servidor web disponible en http://localhost:8080')

    try:
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    finally:
        # cerrar el servidor y el nodo.
        servidor.shutdown()
        servidor.server_close()
        hilo.join()
        nodo.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()