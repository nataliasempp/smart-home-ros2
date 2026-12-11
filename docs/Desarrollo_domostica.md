# Diario de desarrollo: Casa inteligente con ROS

**Equipo:** Natalia y Lucía  
**Inicio:** 9 de diciembre de 2026  
**Lenguaje:** Python  
**Entorno previsto:** ROS 2 Humble (pendiente de confirmación por el profesor).

**Última actualización:** 11 de diciembre de 2026. El estado vigente y el reparto actualizado se encuentran al final; las anotaciones anteriores se conservan como historial cronológico.

## Objetivo

Desarrollar una vivienda inteligente simulada mediante sensores, un agregador, un controlador y actuadores conectados mediante ROS. El sistema deberá permitir pruebas reproducibles y ejecución distribuida entre dos ordenadores.

## 1. Comprobación del entorno

**Fecha:** 09/12/2026  
**Responsable:** Natalia  
**Estado:** Completado.

### Objetivo y justificación

Antes de crear el proyecto se comprueba la instalación existente para evitar reinstalaciones innecesarias y garantizar que se dispone de las herramientas de desarrollo y compilación.

### Comandos ejecutados

```bash
echo "=== VERSION DE UBUNTU ==="
lsb_release -ds

echo "=== VERSION DE ROS ==="
echo $ROS_DISTRO

echo "=== INSTALACIONES DE ROS ==="
ls /opt/ros

echo "=== PYTHON ==="
python3 --version

echo "=== COLCON ==="
command -v colcon

echo "=== GIT ==="
git --version
```

### Resultado real de la terminal

```text
=== VERSION DE UBUNTU ===
Ubuntu 22.04.5 LTS
=== VERSION DE ROS ===
humble
=== INSTALACIONES DE ROS ===
humble
=== PYTHON ===
Python 3.10.12
=== COLCON ===
/usr/bin/colcon
=== GIT ===
git version 2.34.1
```

### Interpretación

| Herramienta | Finalidad | Resultado |
|---|---|---|
| Ubuntu | Sistema operativo | 22.04.5 LTS |
| ROS 2 | Comunicación entre nodos | Humble |
| Python | Implementación de los nodos | 3.10.12 |
| Colcon | Compilación del workspace | Disponible |
| Git | Control de versiones y colaboración | 2.34.1 |

No se han observado errores en esta comprobación. El enunciado utiliza ROS 1 Noetic como referencia; se propone ROS 2 Humble, cuya aceptación académica debe confirmarse.

## 2. Creación del workspace y paquetes

**Fecha:** 09/12/2026  
**Responsable:** Natalia  
**Estado:** Completado.

### Objetivo y justificación

Se propone un workspace independiente en `~/domotica_ws`, para no modificar las prácticas anteriores. Se utilizará un paquete `domotica` de tipo `ament_python` para los nodos y otro `domotica_interfaces` de tipo `ament_cmake` para generar los mensajes y servicios personalizados con rosidl. Esta separación es una decisión técnica de adaptación a ROS 2, no una exigencia del enunciado.

### Comandos ejecutados

```bash
source /opt/ros/humble/setup.bash
mkdir -p ~/domotica_ws/src
cd ~/domotica_ws/src
ros2 pkg create --build-type ament_python --dependencies rclpy std_msgs -- domotica
ros2 pkg create --build-type ament_cmake -- domotica_interfaces
cd ~/domotica_ws
ls src
colcon build --symlink-install
```

### Resultado real de la terminal (extracto)

```text
$ ls src
domotica  domotica_interfaces
$ colcon build --symlink-install
Starting >>> domotica
Starting >>> domotica_interfaces
Finished <<< domotica_interfaces [0.93s]
Finished <<< domotica [1.03s]

Summary: 2 packages finished [1.27s]
```

Los dos paquetes se crearon correctamente. ROS generó `package.xml`, `setup.py`, `setup.cfg`, el módulo Python y las pruebas iniciales para `domotica`; para `domotica_interfaces` generó `package.xml`, `CMakeLists.txt` y las carpetas `src` e `include`.

Durante la creación de ambos paquetes apareció `[WARNING]: Unknown license 'TODO: License declaration'`. Es una advertencia por la licencia provisional, no un fallo de compilación. Queda pendiente acordar y declarar la licencia.

La opción `--symlink-install` facilita el desarrollo de los módulos Python. La compilación inicial verifica la estructura básica, pero todavía no existen mensajes, servicios ni nodos funcionales.

## 3. Definición de interfaces compartidas

**Fecha:** 09/12/2026  
**Responsable:** Natalia  
**Estado:** Completado y verificado.

### Comandos ejecutados y código

Se crean las interfaces comunes para que ambas integrantes puedan desarrollar sus nodos independientemente.

```bash
cd ~/domotica_ws/src/domotica_interfaces
mkdir -p msg srv
cat > msg/Ambiente.msg <<'EOF'
string habitacion
float32 temperatura
float32 luminosidad
EOF
cat > msg/Accesos.msg <<'EOF'
string[] abiertos
EOF
cat > msg/EstadoCasa.msg <<'EOF'
Ambiente ambiente
bool presencia
Accesos accesos
EOF
cat > srv/ControlDispositivo.srv <<'EOF'
string dispositivo
bool encender
---
bool exito
string estado
EOF
cat > CMakeLists.txt <<'EOF'
cmake_minimum_required(VERSION 3.8)
project(domotica_interfaces)
find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/Ambiente.msg"
  "msg/Accesos.msg"
  "msg/EstadoCasa.msg"
  "srv/ControlDispositivo.srv"
)
ament_export_dependencies(rosidl_default_runtime)
ament_package()
EOF
python3 - <<'PYCODE'
from pathlib import Path
p = Path("package.xml")
texto = p.read_text()
dependencias = """
  <buildtool_depend>rosidl_default_generators</buildtool_depend>
  <exec_depend>rosidl_default_runtime</exec_depend>
  <member_of_group>rosidl_interface_packages</member_of_group>
"""
if "rosidl_default_generators" not in texto:
    texto = texto.replace("</package>", dependencias + "\n</package>")
    p.write_text(texto)
p = Path("../domotica/package.xml")
texto = p.read_text()
if "<depend>domotica_interfaces</depend>" not in texto:
    texto = texto.replace("</package>", "  <depend>domotica_interfaces</depend>\n</package>")
    p.write_text(texto)
print("Dependencias configuradas correctamente.")
PYCODE
cd ~/domotica_ws
colcon build --symlink-install
source install/setup.bash
ros2 interface show domotica_interfaces/msg/Ambiente
ros2 interface show domotica_interfaces/msg/Accesos
ros2 interface show domotica_interfaces/msg/EstadoCasa
ros2 interface show domotica_interfaces/srv/ControlDispositivo
```

### Resultados reales

```text
Dependencias configuradas correctamente.
Starting >>> domotica_interfaces
Finished <<< domotica_interfaces [4.10s]
Starting >>> domotica
Finished <<< domotica [1.00s]
Summary: 2 packages finished [5.30s]
=== MENSAJE AMBIENTE ===
string habitacion
float32 temperatura
float32 luminosidad
=== MENSAJE ACCESOS ===
string[] abiertos
=== MENSAJE ESTADO CASA ===
Ambiente ambiente
    string habitacion
    float32 temperatura
    float32 luminosidad
bool presencia
Accesos accesos
    string[] abiertos
=== SERVICIO CONTROL DISPOSITIVO ===
string dispositivo
bool encender
---
bool exito
string estado
```

### Justificación y conclusión

CMake y rosidl generan las interfaces; las dependencias permiten utilizarlas desde el paquete Python. Los tres mensajes y el servicio coinciden con los campos del enunciado. La presencia individual utiliza `std_msgs/Bool`. La compilación y la inspección de interfaces han sido exitosas. Todavía no se ha probado la comunicación entre nodos.

## 4. Repositorio compartido

**Estado:** Repositorio creado y clonado; traslado, compilación y subida pendientes de verificar.

Repositorio: https://github.com/nataliasempp/smart-home-ros2.git

### Comando ejecutado y resultado confirmado

```bash
cd ~/Documentos/UC3M/Asignaturas/Sistemas/TrabajoFinal
git clone https://github.com/nataliasempp/smart-home-ros2.git
```

La clonación finalizó correctamente: se recibieron 3 objetos. No se ha confirmado todavía la invitación a Lucía ni la visibilidad del repositorio.

### Próximos comandos (pendientes de ejecución)

```bash
cd ~/Documentos/UC3M/Asignaturas/Sistemas/TrabajoFinal/smart-home-ros2
mv ~/domotica_ws/src .
cat > .gitignore <<'EOF'
build/
install/
log/
__pycache__/
*.pyc
.vscode/
.idea/
.venv/
EOF
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
ros2 interface show domotica_interfaces/msg/Ambiente
ros2 interface show domotica_interfaces/msg/Accesos
ros2 interface show domotica_interfaces/msg/EstadoCasa
ros2 interface show domotica_interfaces/srv/ControlDispositivo
```

Se traslada únicamente el código fuente para regenerar los artefactos de compilación en la nueva ruta. Se conserva el repositorio Git clonado, sin inicializar otro repositorio. Se recomienda compilar en una terminal nueva para evitar referencias al workspace anterior.

### Publicación pendiente

Tras descargar este diario y copiarlo a la raíz del repositorio:

```bash
git status --short
git add src .gitignore Diario_desarrollo_domotica.md
git commit -m "Add ROS 2 workspace and custom interfaces"
git push
```

La autorización académica de ROS 2 y la licencia siguen pendientes.

## Seguimiento

- [x] Comprobar el entorno de Natalia.
- [ ] Confirmar autorización de ROS 2 con el profesor.
- [ ] Comprobar el entorno de Lucía.
- [x] Crear y compilar workspace y paquetes.
- [ ] Acordar y declarar la licencia de los paquetes.
- [x] Definir mensajes y servicio compartidos.
- [x] Preparar repositorio compartido.
- [ ] Implementar sensores y agregador (Natalia).
- [ ] Implementar controlador y actuadores (Lucía, reparto propuesto).
- [ ] Integrar y probar el sistema juntas.
- [ ] Grabar y reproducir escenarios.
- [ ] Probar ejecución distribuida.
- [ ] Seleccionar extras.
- [ ] Preparar memoria, vídeo y ZIP.

## Incidencia al preparar el primer commit (09/12/2026)

En la nueva ubicación, `ls` mostró `build`, `docs`, `install`, `log`, `README.md` y `src`. Esto confirma que existe la estructura trasladada, pero aún no se ha aportado la salida de la compilación ni de la verificación de interfaces en esta ubicación.

### Comandos ejecutados

```bash
git status --short
git add src .gitignore Diario_desarrollo_domotica.md
git commit -m "Add ROS 2 workspace and custom interfaces"
git push
```

### Resultado observado

```text
?? .gitignore
?? docs/
?? src/
fatal: ruta especificada 'Diario_desarrollo_domotica.md' no concordó con ningún archivo
no hay nada agregado al commit pero hay archivos sin seguimiento presentes
Everything up-to-date
```

Git no encontró el diario en la raíz y no preparó los archivos para el commit. El repositorio remoto no recibió nuevos cambios. La carpeta `docs/` existe, pero falta comprobar su contenido.

### Solución propuesta (pendiente de confirmar)

Guardar la versión actualizada del diario en `docs/Diario_desarrollo_domotica.md`, revisar el contenido de `docs/` y los archivos ignorados y ejecutar:

```bash
ls -la docs
git add .
git status --short
git commit -m "Initial ROS 2 workspace and custom interfaces"
git push
git status
```

Antes del commit, comprobar que no aparecen archivos generados de `build/`, `install/` o `log/` ni datos privados. El objetivo es compartir el código fuente y la documentación con Lucía. La subida sigue pendiente de verificación.

## Resolución de la incidencia y publicación (09/12/2026)

Comandos ejecutados y confirmados:

```bash
ls -la docs
git add .
git status --short
git commit -m "Initial ROS 2 workspace and custom interfaces"
git push
git status
```

El diario estaba en `docs/Desarrollo_domostica.md`, no en la raíz. Se añadieron 16 archivos, incluidos los dos paquetes, las interfaces y el diario. No se incluyeron las carpetas de compilación. El commit `9b77b7b` se publicó en `main` del repositorio `smart-home-ros2`. Git confirmó que la rama estaba actualizada con `origin/main` y el árbol de trabajo limpio. El repositorio ya está preparado para compartir con Lucía (su acceso todavía no se ha verificado).

## Fase 3. Sensor de ambiente (propuesta, pendiente de ejecutar)

Se propone crear una rama `sensores` para trabajar sin interferir con Lucía. El nodo `sensor_ambiente_nodo` publicará `domotica_interfaces/msg/Ambiente` en `/ambiente_topic` a 1 Hz por defecto. Los parámetros `habitacion`, `temperatura` y `luminosidad` podrán modificarse en caliente; `frecuencia` se configura al iniciar el nodo. Los valores iniciales serán salon, 17 grados y 80 lux, adecuados para probar las reglas de calefacción y luz. Se utiliza un perfil constante configurable, permitido por el enunciado, en lugar de valores aleatorios para facilitar pruebas reproducibles. Se registrará el ejecutable en `setup.py`, se compilará y se comprobará con `ros2 topic echo`, `ros2 topic hz` y `ros2 param set`. Aún no se ha ejecutado ni verificado esta fase. Sigue pendiente confirmar la aceptación de ROS 2 y comprobar la compilación en la nueva ubicación.

## Fase 3. Sensor de ambiente: implementación y pruebas (09/12/2026)

El nodo ya está operativo en el repositorio trasladado. La ejecución y recepción de su mensaje verifican que el entorno permite utilizar las interfaces. No se ha recibido la salida exacta de la última compilación ni la confirmación de la rama activa.

Archivo: `src/domotica/domotica/sensor_ambiente.py`. Utiliza `rclpy`, un publicador `Ambiente` con cola de profundidad 10 y un temporizador de periodo `1/frecuencia`. Lee los parámetros de habitación, temperatura y luminosidad en cada publicación. La frecuencia se lee al iniciar. Se registró el ejecutable `sensor_ambiente = domotica.sensor_ambiente:main` en `setup.py`.

Comandos de preparación indicados (no se dispone de su salida literal):

```bash
git switch -c sensores
colcon build --symlink-install
source install/setup.bash
```

Comandos ejecutados y confirmados en las dos terminales:

```bash
# Terminal 1
ros2 run domotica sensor_ambiente
# Terminal 2
cd ~/Documentos/UC3M/Asignaturas/Sistemas/TrabajoFinal/smart-home-ros2
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 topic echo /ambiente_topic
# Tras detener echo con Ctrl+C
ros2 param set /sensor_ambiente_nodo temperatura 26.0
ros2 param set /sensor_ambiente_nodo luminosidad 300.0
ros2 topic hz /ambiente_topic
```

Resultados reales (extractos):

```text
[INFO] Sensor de ambiente iniciado a 1.0 Hz
[INFO] Habitacion: salon | Temperatura: 17.0 C | Luminosidad: 80.0 lux
[INFO] Habitacion: salon | Temperatura: 26.0 C | Luminosidad: 80.0 lux
```

```yaml
habitacion: salon
temperatura: 17.0
luminosidad: 80.0
```

```text
Set parameter successful
Set parameter successful
average rate: 1.000
 min: 1.000s max: 1.000s std dev: 0.00023s window: 3
average rate: 1.000
 min: 1.000s max: 1.000s std dev: 0.00032s window: 5
```

Se confirma la publicación, el tipo de mensaje, el cambio de temperatura en caliente y la frecuencia medida de 1 Hz. El cambio de luminosidad fue aceptado, pero falta ver una lectura publicada con 300 lux. Las pruebas demuestran que los valores pueden forzarse sin reiniciar el nodo, facilitando escenarios reproducibles. Pendiente subir el código del sensor a GitHub.

## Fase 4. Sensor de presencia (siguiente paso, pendiente de ejecutar)

Se utilizará `std_msgs/msg/Bool`, como pide el enunciado, con topic `/presencia_topic`, nodo `sensor_presencia_nodo`, frecuencia inicial de 0,5 Hz (periodo de dos segundos) y parámetro booleano `presencia` inicialmente verdadero. Se leerá el parámetro en cada publicación para simular entradas y salidas de la vivienda. La frecuencia se configura al arrancar. Se registrará `sensor_presencia = domotica.sensor_presencia:main` en `setup.py` y se comprobará con `ros2 topic echo`, `ros2 param set` y `ros2 topic hz`. Los resultados todavía no están disponibles.

## Fase 4. Sensor de presencia: resultados (09/12/2026)

Archivo: `src/domotica/domotica/sensor_presencia.py`. El nodo utiliza un publicador `Bool` y un temporizador de dos segundos. Lee el parámetro booleano `presencia` en cada publicación. El ejecutable previsto en `setup.py` es `sensor_presencia = domotica.sensor_presencia:main`.

Comandos de compilación y registro indicados en el paso anterior, sin salida literal disponible:

```bash
colcon build --symlink-install
source install/setup.bash
```

Comandos de prueba confirmados (se normaliza el texto duplicado al copiar el comando `false`):

```bash
ros2 run domotica sensor_presencia
ros2 param set /sensor_presencia_nodo presencia false
ros2 topic hz /presencia_topic
```

Resultados reales, extractos:

```text
[INFO] Sensor de presencia iniciado a 0.5 Hz
[INFO] Presencia: Hay alguien en casa
Set parameter successful
[INFO] Presencia: Casa vacia
average rate: 0.500
 min: 1.999s max: 2.001s std dev: 0.00047s window: 12
```

El nodo responde al cambio de presencia en caliente y publica a 0,5 Hz (cada dos segundos). No se dispone de la salida de `ros2 topic echo /presencia_topic` ni de la confirmación completa del retorno a `true`; quedan pendientes de comprobar explícitamente. No se ha confirmado la subida de los sensores al repositorio.

## Fase 5. Sensor de accesos (propuesta pendiente de ejecución)

Se propone crear `src/domotica/domotica/sensor_accesos.py`, con nodo `sensor_accesos_nodo`, publicador `Accesos` en `/accesos_topic` y frecuencia inicial de 0,2 Hz (cinco segundos). El parámetro de texto `accesos_abiertos` permitirá especificar nombres separados por comas; el valor `ninguno` generará una lista vacía. Se elige un parámetro de texto para simplificar la configuración desde la terminal, especialmente el caso de cerrar todos los accesos, sin cambiar el tipo de mensaje `string[] abiertos` exigido. Se utilizarán nombres como `ventana_salon` y `puerta_principal` para distinguir ventanas de puertas en las reglas del controlador.

Comandos previstos, todavía no ejecutados:

```bash
colcon build --symlink-install
source install/setup.bash
ros2 run domotica sensor_accesos
ros2 topic echo /accesos_topic
ros2 param set /sensor_accesos_nodo accesos_abiertos ventana_salon
ros2 param set /sensor_accesos_nodo accesos_abiertos 'ventana_salon,puerta_principal'
ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno
ros2 topic hz /accesos_topic
```

Resultados esperados: lista vacía inicialmente, lista con una ventana, lista con dos accesos y lista vacía al cerrar todo. Frecuencia esperada: 0,2 Hz. Pendiente de verificar con resultados reales. La frecuencia se configura al arrancar. Sigue pendiente confirmar la aceptación de ROS 2 por el profesor.

## Fase 5. Sensor de accesos: resultados (09/12/2026)

Se confirma la compilación (`Summary: 2 packages finished [1.73s]`) y la ejecución del tercer sensor. Comandos de prueba ejecutados:

```bash
ros2 run domotica sensor_accesos
# En otra terminal, con el entorno del workspace cargado:
ros2 topic echo /accesos_topic
# Detener echo con Ctrl+C antes de modificar parámetros:
ros2 param set /sensor_accesos_nodo accesos_abiertos ventana_salon
ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno
ros2 topic hz /accesos_topic
```

Resultados reales (extractos):

```text
[INFO] Sensor de accesos iniciado a 0.2 Hz
[INFO] Todas las puertas y ventanas estan cerradas
abiertos: []
Set parameter successful
[INFO] Accesos abiertos: ventana_salon
Set parameter successful
[INFO] Todas las puertas y ventanas estan cerradas
average rate: 0.200
 min: 5.000s max: 5.000s std dev: 0.00024s window: 2
```

El sensor publica cada cinco segundos y responde a la apertura y cierre de la ventana sin reiniciarse. La prueba de varios accesos simultáneos sigue pendiente, igual que la observación directa del mensaje publicado con la ventana abierta.

## Hito: tres sensores operativos

| Sensor | Topic | Frecuencia medida |
|---|---|---|
| Ambiente | `/ambiente_topic` | 1,000 Hz |
| Presencia | `/presencia_topic` | 0,500 Hz |
| Accesos | `/accesos_topic` | 0,200 Hz |

Siguiente commit propuesto (pendiente de confirmar su ejecución):

```bash
git branch --show-current
git add src/domotica
git commit -m "Implement and test environment, presence and access sensors"
git push -u origin sensores
```

Verificar que la rama actual es `sensores` antes de ejecutar el commit. Actualizar también el diario local `docs/Desarrollo_domostica.md` y añadirlo al commit si se desea compartir la documentación en la misma subida. No se ha confirmado todavía el push ni la integración en `main`. El siguiente bloque de desarrollo será el agregador, seguido del launch de sensores. Sigue pendiente confirmar con el profesor la aceptación de ROS 2.

## Fase 6. Agregador (propuesta pendiente de ejecución)

El enunciado exige esperar una lectura nueva de cada sensor, conservar la última de cada tipo y reiniciar el conjunto tras cada publicación. Se utilizará `None` como indicador de lectura pendiente, distinguiéndolo de `False` (casa vacía) y de una lista de accesos vacía. Con `rclpy.spin` y el ejecutor de un hilo, las callbacks se procesan secuencialmente. El nodo no necesita temporizador: publica al completar un conjunto.

Archivo propuesto: `src/domotica/domotica/agregador.py`.

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool
from domotica_interfaces.msg import Ambiente, Accesos, EstadoCasa


class Agregador(Node):

    def __init__(self):
        super().__init__('agregador_nodo')
        self.ambiente = None
        self.presencia = None
        self.accesos = None

        self.publisher_ = self.create_publisher(
            EstadoCasa, 'estado_casa_topic', 10)
        self.sub_ambiente = self.create_subscription(
            Ambiente, 'ambiente_topic', self.recibir_ambiente, 10)
        self.sub_presencia = self.create_subscription(
            Bool, 'presencia_topic', self.recibir_presencia, 10)
        self.sub_accesos = self.create_subscription(
            Accesos, 'accesos_topic', self.recibir_accesos, 10)
        self.get_logger().info('Agregador iniciado. Esperando sensores.')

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
        # False es una lectura de presencia valida, no un dato ausente.
        if any(dato is None for dato in
               (self.ambiente, self.presencia, self.accesos)):
            return

        estado = EstadoCasa()
        estado.ambiente = self.ambiente
        estado.presencia = self.presencia
        estado.accesos = self.accesos
        self.publisher_.publish(estado)
        self.get_logger().info(
            f'Estado publicado: {estado.ambiente.temperatura:.1f} C | '
            f'{estado.ambiente.luminosidad:.1f} lux | '
            f'Presencia: {estado.presencia} | '
            f'Accesos: {list(estado.accesos.abiertos)}')

        # Exigir tres lecturas nuevas para el siguiente estado.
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
```

Registrar `agregador = domotica.agregador:main` en `console_scripts` de `src/domotica/setup.py`. Compilar y cargar el entorno:

```bash
cd ~/Documentos/UC3M/Asignaturas/Sistemas/TrabajoFinal/smart-home-ros2
colcon build --symlink-install
source install/setup.bash
```

Prueba prevista: iniciar agregador y observar `/estado_casa_topic` en otra terminal. Publicar manualmente ambiente (17 y después 22 grados), presencia falsa y finalmente accesos vacíos, mediante `ros2 topic pub --once`. Debe salir un único estado con temperatura 22, presencia falsa y lista vacía. Enviar después solo ambiente (25 grados): no debe salir otro estado. Enviar presencia verdadera y accesos con `ventana_salon`: debe salir un segundo estado completo. No ejecutar los sensores automáticos durante esta prueba.

```bash
ros2 run domotica agregador
# Otra terminal:
ros2 topic echo /estado_casa_topic
# Tercera terminal:
ros2 topic pub --once /ambiente_topic domotica_interfaces/msg/Ambiente '{habitacion: salon, temperatura: 17.0, luminosidad: 80.0}'
ros2 topic pub --once /ambiente_topic domotica_interfaces/msg/Ambiente '{habitacion: salon, temperatura: 22.0, luminosidad: 80.0}'
ros2 topic pub --once /presencia_topic std_msgs/msg/Bool '{data: false}'
ros2 topic pub --once /accesos_topic domotica_interfaces/msg/Accesos '{abiertos: []}'
ros2 topic pub --once /ambiente_topic domotica_interfaces/msg/Ambiente '{habitacion: salon, temperatura: 25.0, luminosidad: 300.0}'
ros2 topic pub --once /presencia_topic std_msgs/msg/Bool '{data: true}'
ros2 topic pub --once /accesos_topic domotica_interfaces/msg/Accesos '{abiertos: [ventana_salon]}'
```

Pendiente: ejecución, resultados reales, prueba con los tres sensores simultáneamente y launch. Commit sugerido tras verificar: `Implement and test house state aggregator`. No se ha confirmado el push anterior de los sensores.

### Resultados reales del agregador (09/12/2026)

Compilación: `Summary: 2 packages finished [1.63s]`. Se ejecutaron `ros2 run domotica agregador`, `ros2 topic echo /estado_casa_topic` y publicaciones manuales de los sensores según la secuencia anterior. La salida registrada fue:

```text
[INFO] Agregador iniciado. Esperando sensores.
[INFO] Estado publicado: 22.0 C | 80.0 lux | Presencia: False | Accesos: []
[INFO] Estado publicado: 25.0 C | 300.0 lux | Presencia: True | Accesos: ['ventana_salon']
```

```yaml
ambiente:
  habitacion: salon
  temperatura: 22.0
  luminosidad: 80.0
presencia: false
accesos:
  abiertos: []
---
ambiente:
  habitacion: salon
  temperatura: 25.0
  luminosidad: 300.0
presencia: true
accesos:
  abiertos:
  - ventana_salon
---
```

Los resultados son coherentes con los tres requisitos del agregador: esperar a los tres sensores, conservar el dato más reciente y reiniciar el ciclo. La publicación del segundo mensaje de ambiente no aparece en el fragmento de comandos recibido, aunque su valor sí consta en la salida. Conviene conservar capturas de la ausencia de publicaciones intermedias como evidencia adicional. Agregador operativo. Push de la rama todavía sin confirmar.

## Fase 7. Launch provisional de sensores y agregador (pendiente de ejecución)

Objetivo: arrancar los cuatro nodos con un comando y permitir desactivar los sensores con `simular_sensores:=false`, para las pruebas manuales y la futura reproducción de rosbag. El controlador, los actuadores y la carga de reglas YAML se añadirán al integrar la parte de Lucía.

```bash
cd ~/Documentos/UC3M/Asignaturas/Sistemas/TrabajoFinal/smart-home-ros2
mkdir -p src/domotica/launch
cat > src/domotica/launch/domotica.launch.py <<'PY'
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    simular = LaunchConfiguration('simular_sensores')
    acciones = [DeclareLaunchArgument('simular_sensores', default_value='true')]

    # Los sensores solo se ejecutan si la simulacion esta activada.
    for sensor in ('sensor_ambiente', 'sensor_presencia', 'sensor_accesos'):
        acciones.append(Node(
            package='domotica', executable=sensor,
            output='screen', condition=IfCondition(simular)))

    # El agregador se ejecuta siempre, tambien al reproducir rosbag.
    acciones.append(Node(
        package='domotica', executable='agregador', output='screen'))
    return LaunchDescription(acciones)
PY
```

Instalar el launch mediante `setup.py` y declarar las dependencias de ejecución:

```bash
python3 - <<'PY'
from pathlib import Path
p = Path('src/domotica/setup.py')
s = p.read_text()
entrada = "('share/domotica/launch', ['launch/domotica.launch.py']),"
if entrada not in s:
    assert 'data_files=[' in s, 'Revisar setup.py'
    s = s.replace('data_files=[', 'data_files=[\n        ' + entrada, 1)
    p.write_text(s)
p = Path('src/domotica/package.xml')
s = p.read_text()
for dep in ('launch', 'launch_ros'):
    etiqueta = f'<exec_depend>{dep}</exec_depend>'
    if etiqueta not in s:
        s = s.replace('</package>', f'  {etiqueta}\n</package>')
p.write_text(s)
PY
colcon build --symlink-install
source install/setup.bash
```

Pruebas previstas (no ejecutadas):

```bash
ros2 launch domotica domotica.launch.py
# Otra terminal, con el entorno cargado:
ros2 node list
ros2 topic list
ros2 topic echo /estado_casa_topic --once
ros2 topic hz /estado_casa_topic
```

Esperar cuatro nodos y un estado aproximadamente cada cinco segundos (0,2 Hz). Detener con Ctrl+C y ejecutar `ros2 launch domotica domotica.launch.py simular_sensores:=false`. Comprobar con `ros2 node list` que solo permanece el agregador y que no publica sin nuevos datos de los tres sensores. Capturar `rqt_graph` con la simulación activa. Pendiente de verificar en el equipo de Natalia.

Commit propuesto: `Add launch file for sensors and aggregator`. La aceptación de ROS 2 por el profesor sigue pendiente de confirmación.

### Resultados reales: launch y pruebas conjuntas (9 de diciembre de 2026)

Se ejecutó `ros2 launch domotica domotica.launch.py` y se verificó la comunicación simultánea de los cuatro nodos. La lista de nodos mostró `/agregador_nodo`, `/sensor_accesos_nodo`, `/sensor_ambiente_nodo` y `/sensor_presencia_nodo`. Los topics propios fueron `/accesos_topic`, `/ambiente_topic`, `/estado_casa_topic` y `/presencia_topic`, además de `/parameter_events` y `/rosout`.

La ejecución de `ros2 topic echo /estado_casa_topic --once` devolvió:

```yaml
ambiente:
  habitacion: salon
  temperatura: 17.0
  luminosidad: 80.0
presencia: true
accesos:
  abiertos: []
```

La medición mediante `ros2 topic hz /estado_casa_topic` dio 0.200 Hz, con intervalos mínimo y máximo de 5.000 s y desviaciones de 0.00022 y 0.00023 s (ventanas de 2 y 3 intervalos). El resultado coincide con la frecuencia del sensor más lento. Las trazas del agregador muestran estados sucesivos cada cinco segundos. Al pulsar Ctrl+C los cuatro procesos finalizaron limpiamente.

Se ejecutó `rqt_graph`. La captura muestra los tres sensores conectados mediante sus respectivos topics al agregador. El topic de salida no aparece con los filtros de topics terminales activos y sin controlador suscrito. Guardar la captura en `docs/imagenes/01_grafo_sensores_agregador.png` (nombre propuesto). El grafo definitivo se obtendrá tras integrar el controlador.

Prueba del argumento obligatorio:

```bash
ros2 launch domotica domotica.launch.py simular_sensores:=false
# En otra terminal:
ros2 node list
```

Resultado real: únicamente `/agregador_nodo`. El launch informó que solo arrancó el agregador, esperando sensores. Queda verificada la desactivación de sensores. La reproducción de rosbag todavía no se ha probado.

### Cierre del bloque individual y próximos pasos

Los tres sensores, el agregador y el launch parcial están implementados y probados. Pendiente de confirmar la subida de los últimos cambios a GitHub y la integración con Lucía. El launch definitivo deberá cargar `config/reglas.yaml` y ejecutar el controlador y los actuadores. Quedan pendientes las pruebas de automatización, dos grabaciones de los topics de sensores y su reproducción, la comunicación distribuida, memoria y vídeo. También queda pendiente confirmar la aceptación de ROS 2 por el profesor. Las pruebas menores de luminosidad publicada tras el cambio, retorno de presencia a true y apertura simultánea de dos accesos se pueden completar durante la integración.

Comandos propuestos para cerrar el bloque (no consta su ejecución):

```bash
git branch --show-current
git status --short
git add src/domotica docs/
git commit -m "Complete sensor subsystem and validate launch integration"
git push -u origin sensores
```

Si la rama actual es `sensores`, crear posteriormente una pull request hacia `main` y coordinar la integración con Lucía, especialmente los cambios compartidos en `setup.py` y `package.xml`.

### Confirmación de subida a GitHub (9 de diciembre de 2026, 13:16)

Comandos ejecutados:

```bash
git branch --show-current
git status --short
git add src/domotica docs/
git commit -m "Complete sensor subsystem and validate launch integration"
git push -u origin sensores
```

Resultados reales: rama `sensores`; se modificaron `src/domotica/package.xml` y `src/domotica/setup.py` y se añadió `src/domotica/launch/domotica.launch.py`. Commit `06385bb`, 3 archivos modificados, 46 inserciones. La subida remota fue correcta (`7c6576c..06385bb sensores -> sensores`) y quedó configurado el seguimiento de `origin/sensores`. No aparecieron cambios en docs en esta salida: no se confirma que el diario local esté actualizado en GitHub.

Siguiente paso propuesto, todavía pendiente: crear una pull request de `sensores` hacia `main`, revisar conflictos con Lucía y fusionar cuando proceda. Título propuesto: `Complete sensor subsystem and house state aggregation`. Tras la fusión, actualizar main local con `git switch main` y `git pull --ff-only`. Para extras, crear una rama independiente `panel-web` desde main actualizado. La autorización del profesor para ROS 2 sigue sin confirmar.


## Fase 9. Controlador básico y reglas (propuesta aceptada, ejecución pendiente)

Nuevo reparto acordado por Natalia: Natalia completa la Parte 1; Lucía implementará la Parte 2 (actuadores, servicio, adaptación del controlador y errores); ambas harán integración, rosbag, ejecución distribuida y entrega. Avisar a Lucía antes de editar el controlador para evitar duplicidades.

El controlador mantiene estados simulados inicialmente apagados. Conserva el estado de calefacción entre ambos umbrales, emite acciones solo ante cambios y avisa al comenzar una situación de ahorro energético. Los umbrales se cargan exclusivamente desde YAML. El siguiente script crea los archivos y modifica setup.py y el launch existente. No se ha ejecutado en el equipo de Natalia.

```bash
#!/usr/bin/env bash
set -e
cd ~/Documentos/UC3M/Asignaturas/Sistemas/TrabajoFinal/smart-home-ros2
mkdir -p src/domotica/config
cat > src/domotica/domotica/controlador.py <<'PY'
import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter
from domotica_interfaces.msg import EstadoCasa


class Controlador(Node):
    def __init__(self):
        super().__init__('controlador_nodo')
        self.declare_parameter('temp_min', Parameter.Type.DOUBLE)
        self.declare_parameter('temp_max', Parameter.Type.DOUBLE)
        self.declare_parameter('lux_min', Parameter.Type.DOUBLE)
        # Estado simulado de los dispositivos, inicialmente apagados.
        self.dispositivos = dict(luz=False, calefaccion=False, alarma=False)
        self.aviso_activo = False
        self.sub = self.create_subscription(
            EstadoCasa, 'estado_casa_topic', self.recibir_estado, 10)
        self.get_logger().info('Controlador iniciado. Esperando estado de la casa.')

    def cambiar_estado(self, dispositivo, encender):
        # Parte 1: solo registrar cambios. Parte 2: llamar al servicio.
        if self.dispositivos[dispositivo] != encender:
            self.dispositivos[dispositivo] = encender
            accion = 'encender' if encender else 'apagar'
            self.get_logger().info(f'ACCION: {accion} {dispositivo}')

    def recibir_estado(self, estado):
        temp_min = self.get_parameter('temp_min').value
        temp_max = self.get_parameter('temp_max').value
        lux_min = self.get_parameter('lux_min').value
        temperatura = estado.ambiente.temperatura
        presencia = estado.presencia
        abiertos = estado.accesos.abiertos

        # Histeresis: entre ambos umbrales se conserva el estado anterior.
        if not presencia or temperatura > temp_max:
            self.cambiar_estado('calefaccion', False)
        elif temperatura < temp_min:
            self.cambiar_estado('calefaccion', True)

        self.cambiar_estado('luz', presencia and estado.ambiente.luminosidad < lux_min)
        self.cambiar_estado('alarma', not presencia and bool(abiertos))

        # Aviso una vez al comenzar cada situacion de desperdicio energetico.
        aviso = self.dispositivos['calefaccion'] and any(
            acceso.lower().startswith('ventana_') for acceso in abiertos)
        if aviso and not self.aviso_activo:
            self.get_logger().warn('Ahorro energetico: calefaccion encendida con ventana abierta')
        self.aviso_activo = aviso


def main(args=None):
    rclpy.init(args=args)
    nodo = Controlador()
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
PY
cat > src/domotica/config/reglas.yaml <<'YAML'
controlador_nodo:
  ros__parameters:
    temp_min: 19.0
    temp_max: 24.0
    lux_min: 150.0
YAML
# Los umbrales se definen exclusivamente en YAML.
python3 - <<'PY'
from pathlib import Path
p = Path('src/domotica/setup.py')
s = p.read_text()
if 'controlador = domotica.controlador:main' not in s:
    assert "'console_scripts': [" in s
    s = s.replace("'console_scripts': [", "'console_scripts': [\n            'controlador = domotica.controlador:main',", 1)
if 'share/domotica/config' not in s:
    assert 'data_files=[' in s
    s = s.replace('data_files=[', "data_files=[\n        ('share/domotica/config', ['config/reglas.yaml']),", 1)
p.write_text(s)
p = Path('src/domotica/launch/domotica.launch.py')
s = p.read_text()
if "executable='controlador'" not in s:
    s = 'from launch_ros.substitutions import FindPackageShare\nfrom launch.substitutions import PathJoinSubstitution\n' + s
    assert '    return LaunchDescription(acciones)' in s
    s = s.replace('    return LaunchDescription(acciones)', '''    acciones.append(Node(
        package='domotica',
        executable='controlador',
        name='controlador_nodo',
        output='screen',
        parameters=[PathJoinSubstitution([
            FindPackageShare('domotica'), 'config', 'reglas.yaml'])]
    ))

    return LaunchDescription(acciones)''', 1)
p.write_text(s)
print('Controlador, YAML y launch preparados.')
PY
source /opt/ros/humble/setup.bash
colcon build --symlink-install
```

Pruebas previstas: iniciar `ros2 launch domotica domotica.launch.py`; comprobar encendido de luz y calefacción con los valores iniciales, mantener calefacción a 21 grados, apagarla a 25, encenderla a 17, abrir ventana_salon y comprobar WARN, establecer presencia false y comprobar apagado de luz/calefacción y activación de alarma, cerrar accesos y comprobar apagado de alarma. Esperar al menos un ciclo completo entre cambios y comprobar ausencia de órdenes repetidas. Verificar `ros2 param get /controlador_nodo temp_min` y grafo con cinco nodos. Pendiente de ejecución. Commit propuesto: `Implement rule-based home controller and YAML configuration`.

### 09/12/2026. Resultados reales del controlador básico

Estado: implementación ejecutada en Ubuntu 22.04 con ROS 2 Humble. Los cinco nodos del launch intercambian información y el controlador emite decisiones simuladas. No se han implementado aún los actuadores ni las llamadas al servicio.

| Escenario | Evidencia observada | Resultado |
|---|---|---|
| Temperatura intermedia de 21 °C, presencia verdadera, 80 lux | Estados sucesivos sin orden de apagado; posteriormente se apaga a 25 °C | Histéresis correcta |
| Temperatura de 25 °C | `ACCION: apagar calefaccion` | Correcto |
| Temperatura de 17 °C | `ACCION: encender calefaccion` | Correcto |
| Apertura de ventana_salon | `Ahorro energetico: calefaccion encendida con ventana abierta` (WARN) | Correcto |
| Ausencia con ventana abierta | Apagar calefaccion, apagar luz, encender alarma | Correcto |
| Regreso con ventana abierta | Encender calefaccion, encender luz, apagar alarma, nuevo WARN | Correcto |
| Luminosidad de 300 lux | `ACCION: apagar luz` | Correcto |
| Estados repetidos | No se observan nuevas órdenes en los intervalos registrados | Correcto en las muestras |
| Cierre de todos los accesos con ausencia | No consta en la salida recibida | Pendiente |

Extracto de evidencia real (selección de líneas del registro aportado):

```text
[1796819318.628204602] [agregador_nodo]: Estado publicado: 25.0 C | 80.0 lux | Presencia: True | Accesos: []
[1796819318.628599197] [controlador_nodo]: ACCION: apagar calefaccion
[1796819333.628794040] [controlador_nodo]: ACCION: encender calefaccion
[1796819348.629494405] [controlador_nodo]: Ahorro energetico: calefaccion encendida con ventana abierta
[1796819363.629194323] [controlador_nodo]: ACCION: apagar calefaccion
[1796819363.629700719] [controlador_nodo]: ACCION: apagar luz
[1796819363.630146941] [controlador_nodo]: ACCION: encender alarma
[1796819378.628743682] [controlador_nodo]: ACCION: encender calefaccion
[1796819378.629308799] [controlador_nodo]: ACCION: encender luz
[1796819378.629775228] [controlador_nodo]: ACCION: apagar alarma
[1796819393.628670075] [controlador_nodo]: ACCION: apagar luz
```

Comandos de consulta ejecutados y resultados reales:

```bash
ros2 param get /controlador_nodo temp_min
ros2 param get /controlador_nodo temp_max
ros2 param get /controlador_nodo lux_min
```

```text
Double value is: 19.0
Double value is: 24.0
Double value is: 150.0
```

Se confirma que los tres parámetros están disponibles en ejecución con los valores de referencia del YAML. La salida compartida no contiene el arranque completo, por lo que las órdenes iniciales no se registran como evidencia directa.

### Próximos pasos (pendientes, no ejecutados)

1. Con el launch activo y la ventana abierta, establecer `ros2 param set /sensor_presencia_nodo presencia false`, esperar un estado completo y comprobar activación de alarma. Ejecutar `ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno`, esperar un estado completo y comprobar apagado de alarma. Si se ha reiniciado el sistema, abrir antes la ventana con `ros2 param set /sensor_accesos_nodo accesos_abiertos ventana_salon`.
2. Ejecutar `rqt_graph` y guardar el grafo de los cinco nodos. Comprobar también `ros2 launch domotica domotica.launch.py simular_sensores:=false` tras detener el launch anterior: deben quedar agregador y controlador.
3. Actualizar el documento local `docs/Desarrollo_domostica.md` con este diario, revisar `git status --short`, añadir `src/domotica` y `docs/Desarrollo_domostica.md`, realizar commit `Implement rule-based home controller and YAML configuration` y subir la rama `sensores`. Verificar antes de fusionar con main y avisar a Lucía.
4. Lucía: implementar actuadores, servicio y adaptar el método cambiar_estado para realizar llamadas asíncronas, comprobar éxito y gestionar indisponibilidad con tiempo límite. No marcar estados como ejecutados si la llamada falla.
5. Ambas: integración, pruebas de servicios, dos escenarios rosbag con solo los tres topics de sensores, reproducción con sensores desactivados, ejecución distribuida, grafo final, memoria y vídeo. Rosbag forma parte de los requisitos de la Parte 1 aunque se ha acordado realizarlo juntas. Sigue pendiente confirmar la aceptación de ROS 2 por el profesor.

### 09/12/2026. Cierre de las pruebas de automatización

Se verificó el encendido inicial de calefacción y luz (17 °C, 80 lux, presencia verdadera, accesos cerrados). La primera repetición de la prueba de alarma no modificó la presencia, por lo que la alarma permaneció apagada correctamente. Se repitió la prueba estableciendo presencia falsa antes de cerrar la ventana.

Comandos de la secuencia de prueba:

```bash
ros2 param set /sensor_accesos_nodo accesos_abiertos ventana_salon
sleep 7
ros2 param set /sensor_presencia_nodo presencia false
sleep 7
ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno
sleep 7
```

El intervalo permite recibir un conjunto completo de lecturas. Evidencia real seleccionada de las terminales:

```text
[1796819927.950894797] [controlador_nodo]: ACCION: encender calefaccion
[1796819927.951384504] [controlador_nodo]: ACCION: encender luz
[1796820147.950916975] [agregador_nodo]: Estado publicado: 17.0 C | 80.0 lux | Presencia: False | Accesos: ['ventana_salon']
[1796820147.951407623] [controlador_nodo]: ACCION: apagar calefaccion
[1796820147.951940991] [controlador_nodo]: ACCION: apagar luz
[1796820147.952430997] [controlador_nodo]: ACCION: encender alarma
[1796820152.950582046] [agregador_nodo]: Estado publicado: 17.0 C | 80.0 lux | Presencia: False | Accesos: []
[1796820152.950923635] [controlador_nodo]: ACCION: apagar alarma
```

Resultado: verificada la desactivación de alarma por cierre de accesos sin presencia. No se repiten órdenes en los siguientes estados registrados. Los cinco procesos finalizaron limpiamente al pulsar Ctrl+C.

Para aislar los mensajes del controlador se ejecutó:

```bash
ros2 topic echo /rosout --filter "m.name == 'controlador_nodo'"
```

`ros2 node list` confirmó los cinco nodos. La captura de rqt_graph muestra presencia, accesos, agregador y controlador, pero omite ambiente. El registro confirma lecturas de ambiente y estados agregados correctos; falta verificar los extremos del topic y resolver la visualización. Próximos comandos, pendientes de ejecución:

```bash
ros2 topic info /ambiente_topic --verbose
```

Desactivar los filtros Dead sinks, Leaf topics, Debug y Unreachable en rqt_graph y actualizar. Guardar la captura completa si se obtiene. No modificar código sin evidencia de fallo de comunicación.

Pendiente: comprobar launch actualizado con simular_sensores:=false (agregador y controlador), actualizar diario local, commit y push del controlador. Rosbag, integración de servicios y ejecución distribuida se reservan para el trabajo conjunto. La aceptación de ROS 2 sigue sin confirmación explícita.

### 09/12/2026. Verificación de la comunicación y grafo completo de la Parte 1

Se investigó la ausencia del sensor de ambiente en rqt_graph sin modificar el código. Con el launch activo se ejecutó:

```bash
ros2 topic info /ambiente_topic --verbose
```

Resultado real relevante:

```text
Type: domotica_interfaces/msg/Ambiente
Publisher count: 1
Node name: sensor_ambiente_nodo
Endpoint type: PUBLISHER
Reliability: RELIABLE
Durability: VOLATILE
Subscription count: 1
Node name: agregador_nodo
Endpoint type: SUBSCRIPTION
Reliability: RELIABLE
Durability: VOLATILE
```

Se confirmó que el sensor publica y el agregador está suscrito al mismo topic con políticas QoS compatibles. Los registros anteriores también demuestran la recepción efectiva de las lecturas. RELIABLE establece una política de entrega fiable y VOLATILE implica que no se mantienen muestras históricas para nuevos suscriptores. El problema observado era de representación del grafo, no un fallo demostrado del código.

Se propuso cerrar rqt_graph, mantener el launch activo y reiniciar el daemon de ROS 2:

```bash
ros2 daemon stop
ros2 daemon start
ros2 node list
rqt_graph
```

No se recibió la salida de estos comandos, pero la captura posterior sí confirma que aparecen los cinco nodos y los cuatro topics propios. En ella también aparecen /rosout y nodos auxiliares de ROS 2. Se recomendó activar los filtros de depuración y de topics sin conexiones útiles, conservando el grafo completo si algún nodo volvía a desaparecer.

Natalia guardó el PNG en `docs/capturas/01_grafo_parte1.png`, tal como confirma la captura del explorador de archivos. El contenido exacto del PNG guardado no se ha inspeccionado directamente; la última imagen completa compartida de rqt_graph sí muestra toda la arquitectura.

![Grafo de nodos de la Parte 1](capturas/01_grafo_parte1.png)

### 09/12/2026. Preparación del commit del controlador

En GitHub Desktop, repositorio `smart-home-ros2`, rama `sensores`, aparecen cinco archivos seleccionados:

- `docs/capturas/01_grafo_parte1.png`
- `src/domotica/config/reglas.yaml`
- `src/domotica/domotica/controlador.py`
- `src/domotica/launch/domotica.launch.py`
- `src/domotica/setup.py`

Título elegido para el commit:

```text
Parte 1: controlador, reglas de automatización y grafo de nodos
```

Descripción:

- Implementación del controlador de la vivienda.
- Configuración de los umbrales de temperatura y luminosidad mediante YAML.
- Implementación y validación de las reglas de calefacción, iluminación y alarma.
- Incorporación del aviso de ahorro energético.
- Actualización del launch para ejecutar los cinco nodos.
- Comprobación del funcionamiento conjunto del sistema.
- Incorporación del grafo de nodos obtenido mediante rqt_graph.

Pasos previstos: Commit to sensores y Push origin. La ejecución del commit y push aún no está confirmada. El diario tampoco figuraba entre los cambios de GitHub Desktop, por lo que debe actualizarse en `docs/Desarrollo_domostica.md`.

### Estado actualizado y reparto

| Tarea | Responsable | Estado |
|---|---|---|
| Entorno, paquetes, interfaces y repositorio | Natalia | Completado |
| Tres sensores y agregador | Natalia | Implementados y probados |
| Controlador básico y reglas YAML | Natalia | Implementados y probados |
| Launch de cinco nodos | Natalia | Ejecución normal verificada |
| Grafo de cinco nodos | Natalia | Obtenido; PNG guardado |
| Launch actualizado sin sensores | Natalia | Pendiente de verificar |
| Commit y push del controlador y grafo | Natalia | Pendiente de confirmar |
| Actuadores y servidor del servicio | Lucía | Pendiente de conocer avances |
| Cliente del servicio, respuestas y errores | Lucía | Pendiente de conocer avances |
| Integración, launch definitivo y pruebas | Ambas | Pendiente |
| Dos grabaciones y reproducción con rosbag | Ambas | Pendiente; requisito de Parte 1 |
| Ejecución distribuida | Ambas | Pendiente |
| Extras, memoria y vídeo | Ambas | Pendiente / documentación iniciada |

El desarrollo individual principal de Natalia queda realizado. Las decisiones del controlador todavía son simuladas por terminal; no equivalen a llamadas exitosas a actuadores. Sigue pendiente confirmar con el profesor la aceptación de ROS 2 Humble y resolver las comprobaciones menores anotadas anteriormente. No se ha iniciado todavía ningún extra.

## Actualización del 11/12/2026: desarrollo de la Parte 2

**Responsable:** Natalia. Se propone que Lucía se encargue de los extras, previa coordinación para evitar duplicar trabajo. Rosbag, ejecución distribuida y entrega se mantienen como tareas conjuntas.

### Fase 11. Rama de desarrollo y servidor de actuadores

La salida de Git confirma que la Parte 1 se integró mediante PR #1 (`a4dd673` en `main`), incluyendo el commit `f6cec6c`. Se creó la rama `servicios-actuadores` con el árbol limpio:

```bash
cd ~/Documentos/UC3M/Asignaturas/Sistemas/TrabajoFinal/smart-home-ros2
git status
git branch --show-current
git log -3 --oneline
git switch main
git pull origin main
git switch -c servicios-actuadores
```

Se creó `src/domotica/domotica/actuadores.py` con un nodo `Actuadores` que usa `create_service(ControlDispositivo, 'controlar_dispositivo', ...)`. Mantiene un diccionario de estados booleanos de luz, calefacción y alarma, inicialmente apagados. Rechaza dispositivos desconocidos con `exito=False`; las peticiones válidas devuelven `exito=True` y el estado ON/OFF. Solo registra cambios efectivos. En `setup.py` se añadió `actuadores = domotica.actuadores:main` a `console_scripts`.

La interfaz compartida ya estaba definida:

```text
string dispositivo
bool encender
---
bool exito
string estado
```

### Fase 12. Compilación y pruebas independientes

```bash
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
ros2 run domotica actuadores
```

Compilación real: dos paquetes terminados en 1,83 s, sin errores. En otra terminal con el entorno cargado:

```bash
ros2 service list
ros2 service type /controlar_dispositivo
ros2 service call /controlar_dispositivo domotica_interfaces/srv/ControlDispositivo "{dispositivo: 'luz', encender: true}"
ros2 service call /controlar_dispositivo domotica_interfaces/srv/ControlDispositivo "{dispositivo: 'calefaccion', encender: true}"
ros2 service call /controlar_dispositivo domotica_interfaces/srv/ControlDispositivo "{dispositivo: 'alarma', encender: true}"
ros2 service call /controlar_dispositivo domotica_interfaces/srv/ControlDispositivo "{dispositivo: 'luz', encender: false}"
ros2 service call /controlar_dispositivo domotica_interfaces/srv/ControlDispositivo "{dispositivo: 'television', encender: true}"
ros2 service call /controlar_dispositivo domotica_interfaces/srv/ControlDispositivo "{dispositivo: 'luz', encender: false}"
```

| Petición | Respuesta real | Resultado |
|---|---|---|
| Luz ON | True, luz: ON | Correcto |
| Calefacción ON | True, calefaccion: ON | Correcto |
| Alarma ON | True, alarma: ON | Correcto |
| Luz OFF | True, luz: OFF | Correcto |
| Televisión ON | False, Dispositivo desconocido: television | Correcto |
| Luz OFF repetida | True, luz: OFF; sin nuevo log de cambio | Correcto |

Se confirmó el commit `f943064` publicado en `origin/servicios-actuadores`: Implementación del nodo de actuadores y servidor del servicio.

### Fases 13 y 14. Cliente asíncrono y gestión de errores

Se modificó `src/domotica/domotica/controlador.py` sin cambiar los umbrales ni las reglas de automatización. Se añadió el cliente `create_client(ControlDispositivo, 'controlar_dispositivo')`, con peticiones `call_async()` y un temporizador de 0,5 s. Se mantienen tres estructuras: estados deseados, estados confirmados y peticiones pendientes por dispositivo. Se comprueba `respuesta.exito` antes de actualizar el estado confirmado; no se envían peticiones duplicadas mientras hay una pendiente. Se comprueba `service_is_ready()` sin bloquear el callback. Si no está disponible, se registra un aviso y se reintenta automáticamente. Se utiliza `time.monotonic()` para limitar la espera de respuesta a 2 s; ante timeout se elimina la petición pendiente y se marca el estado como desconocido para permitir reintentos. El aviso energético se basa en el estado confirmado de calefacción.

La histéresis conserva el estado deseado entre 19 y 24 °C; la luz se activa con presencia y menos de 150 lux; la alarma con ausencia y accesos abiertos. Se mantienen los parámetros YAML originales.

Limitaciones: el timeout y los errores de respuesta del cliente no se han provocado específicamente en pruebas. El arranque conjunto supone dispositivos inicialmente apagados. La resincronización después de reiniciar un nodo de forma independiente o modificar actuadores desde otro cliente no está garantizada; la consulta de estado puede ser una ampliación. Cancelar un futuro local no garantiza cancelar la ejecución remota.

### Fase 15. Launch definitivo

Se incorporó `actuadores` a `src/domotica/launch/domotica.launch.py` fuera de la condición de simulación. Se recompiló con `colcon build --symlink-install`: dos paquetes terminados en 1,63 s.

```bash
ros2 launch domotica domotica.launch.py simular_sensores:=true
ros2 node list
ros2 service list
ros2 node info /controlador_nodo
ros2 node info /actuadores_nodo
```

Se verificaron los seis nodos y el cliente y servidor del mismo servicio. En el primer arranque se detuvo el sistema antes de la primera publicación de accesos; se repitió para comprobar las acciones automáticas.

### Fase 16. Pruebas conjuntas

Con el launch activo se observó `/rosout` y se modificaron los parámetros desde una tercera terminal. El comando original con `--filter` y `--field msg` juntos produjo `AttributeError: 'str' object has no attribute 'name'` en Humble porque el filtro recibió el campo de texto. Se solucionó sin modificar el código:

```bash
ros2 topic echo /rosout --filter "m.name in ['controlador_nodo', 'actuadores_nodo']" | grep --line-buffered '^msg:'
```

Pruebas de confort ejecutadas (esperar a cada publicación agregada):

```bash
ros2 param set /sensor_ambiente_nodo temperatura 21.0
ros2 param set /sensor_ambiente_nodo temperatura 25.0
ros2 param set /sensor_ambiente_nodo temperatura 17.0
ros2 param set /sensor_accesos_nodo accesos_abiertos ventana_salon
ros2 param set /sensor_ambiente_nodo luminosidad 300.0
ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno
ros2 param set /sensor_ambiente_nodo luminosidad 80.0
```

Resultados confirmados: arranque con luz y calefacción ON; a 21 °C se mantiene la calefacción ON sin nueva orden, a 25 °C OFF y a 17 °C ON; ventana abierta genera aviso energético; a 300 lux luz OFF y a 80 lux ON. Todas las transiciones efectuadas devolvieron `SERVICIO OK`. La primera prueba de ausencia no llegó al estado agregado porque se restableció la presencia antes del siguiente ciclo de accesos (5 s). Se repitió con pausas de 10 s:

```bash
ros2 param set /sensor_accesos_nodo accesos_abiertos ventana_salon
sleep 10
ros2 param set /sensor_presencia_nodo presencia false
sleep 10
ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno
sleep 10
ros2 param set /sensor_accesos_nodo accesos_abiertos puerta_principal
sleep 10
ros2 param set /sensor_presencia_nodo presencia true
sleep 10
ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno
sleep 10
```

| Escenario | Calefacción | Luz | Alarma |
|---|---|---|---|
| Inicial | ON | ON | OFF |
| Ventana abierta | ON | ON | OFF |
| Casa vacía y ventana abierta | OFF | OFF | ON |
| Casa vacía y ventana cerrada | OFF | OFF | OFF |
| Casa vacía y puerta abierta | OFF | OFF | ON |
| Regreso a casa | ON | ON | OFF |
| Accesos cerrados | ON | ON | OFF |

Todos los escenarios de la tabla se verificaron en los logs. Se confirmó que no aparece aviso energético al regresar con solo una puerta abierta. Cierre limpio de los seis nodos. No se verificó específicamente la histéresis descendente a 21 °C tras apagar ni los valores límite exactos.

#### Launch sin sensores y recuperación del servicio

```bash
ros2 launch domotica domotica.launch.py simular_sensores:=false
# En otra terminal:
ros2 node list
```

Resultado: `/actuadores_nodo`, `/agregador_nodo`, `/controlador_nodo`. Se detuvo el launch y se ejecutó el controlador por separado:

```bash
ros2 run domotica controlador --ros-args --params-file src/domotica/config/reglas.yaml
```

En otra terminal:

```bash
ros2 topic pub --once /estado_casa_topic domotica_interfaces/msg/EstadoCasa "{ambiente: {habitacion: 'salon', temperatura: 17.0, luminosidad: 80.0}, presencia: true, accesos: {abiertos: []}}"
ros2 run domotica actuadores
```

Resultado real del controlador:

```text
Servicio controlar_dispositivo no disponible. Se reintentara automaticamente.
Servicio controlar_dispositivo recuperado.
SERVICIO OK: luz: ON
SERVICIO OK: calefaccion: ON
```

El servidor se inició aproximadamente 96 s después del aviso, ejecutó ambas acciones y el controlador confirmó las respuestas sin publicar un nuevo estado de vivienda. Se demuestra ausencia inicial y recuperación automática, no una prueba de reinicio con estados previos divergentes.

### Fase 17. Grafo y evidencias

Con los seis nodos activos se abrió `ros2 run rqt_graph rqt_graph`. En distintas actualizaciones faltaron alternativamente ambiente o presencia. Se ejecutaron `ros2 daemon stop` y `ros2 daemon start`, se actualizaron filtros y se comprobó la arquitectura mediante CLI. La captura de Parte 2 es parcial: no muestra el publicador de ambiente ni los actuadores; los cuatro topics propios sí aparecen. No se modificó código para resolver una incidencia gráfica.

![Grafo parcial de topics de la Parte 2](capturas/02_grafo_parte2.png)

```bash
{
    echo "=== NODOS ACTIVOS ==="
    ros2 node list
    echo "=== SENSOR DE AMBIENTE ==="
    ros2 topic info /ambiente_topic --verbose
    echo "=== CLIENTE DEL SERVICIO ==="
    ros2 node info /controlador_nodo
    echo "=== SERVIDOR DEL SERVICIO ==="
    ros2 node info /actuadores_nodo
    echo "=== TIPO DEL SERVICIO ==="
    ros2 service type /controlar_dispositivo
} | tee docs/capturas/03_verificacion_arquitectura.txt
```

[Verificación real de la arquitectura](capturas/03_verificacion_arquitectura.txt). Confirma los seis nodos más el auxiliar rqt, un publicador y un suscriptor de ambiente con QoS RELIABLE/VOLATILE, el controlador como cliente y los actuadores como servidor de `ControlDispositivo`.

Esquema lógico complementario (no captura de rqt):

```mermaid
flowchart LR
 A[sensor_ambiente_nodo] -->|ambiente_topic| G[agregador_nodo]
 P[sensor_presencia_nodo] -->|presencia_topic| G
 X[sensor_accesos_nodo] -->|accesos_topic| G
 G -->|estado_casa_topic| C[controlador_nodo]
 C -->|Petición controlar_dispositivo| D[actuadores_nodo]
 D -->|Respuesta exito y estado| C
```

### Fase 18. Estado actual y próximos pasos

| Tarea | Responsable | Estado |
|---|---|---|
| Programación básica Partes 1 y 2 | Natalia | Implementada, pruebas principales superadas |
| Grafo y evidencia CLI | Natalia | Obtenidos; grafo Parte 2 parcial |
| Diario y commit final Parte 2 | Natalia | Diario actualizado; integración en main realizada según el seguimiento de GitHub Desktop |
| Extras (panel web, watchdog, consulta de estado u otros) | Lucía | Nuevo reparto: Lucía desarrollará los extras; avance por confirmar |
| Dos escenarios rosbag: grabación y reproducción | Ambas | Pendiente, obligatorio |
| Ejecución distribuida y pruebas de red | Ambas | Pendiente, obligatorio |
| Integración, validación final, memoria, vídeo y ZIP | Ambas | Pendiente |

Puntos a revisar: timeout real de respuesta, sincronización tras reinicios independientes, pruebas adicionales de límites e histéresis si procede, licencia del paquete y aceptación de ROS 2 por el profesor. Las comprobaciones anteriores no sustituyen las pruebas distribuidas ni rosbag. No se da por realizada ninguna ampliación opcional.


## Parte 3. Preparación de la ejecución distribuida (11/12/2026)

### Fases 19 y 20. Separación de launch y configuración común

Desde `main`, actualizado con `origin/main`, se creó la rama `ejecucion-distribuida`:

```bash
git switch main
git pull origin main
git switch -c ejecucion-distribuida
```

Se creó `src/domotica/launch/sensores.launch.py` con los tres ejecutables `sensor_ambiente`, `sensor_presencia` y `sensor_accesos`, registrados con sus nombres habituales. Se añadió `launch/sensores.launch.py` a la lista de archivos instalados de `src/domotica/setup.py`. Se mantienen los seis nodos existentes sin modificaciones.

```bash
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
```

Resultado: ambos paquetes compilados correctamente (1,68 s). Se creó `scripts/configurar_red.sh` con:

```bash
#!/bin/bash
export ROS_DOMAIN_ID=42
export ROS_LOCALHOST_ONLY=0
echo "Configuracion de red ROS 2"
echo "ROS_DOMAIN_ID=$ROS_DOMAIN_ID"
echo "ROS_LOCALHOST_ONLY=$ROS_LOCALHOST_ONLY"
```

El dominio 42 es una elección del proyecto, no una exigencia del enunciado. Debe ser común a ambos equipos. La configuración no garantiza por sí sola el descubrimiento DDS por WiFi.

### Fases 21 a 24. Validación local en dos procesos independientes

En cada terminal se cargó el entorno desde la raíz del repositorio:

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
source scripts/configurar_red.sh
```

Terminal 1 (sensores): `ros2 launch domotica sensores.launch.py`.

Terminal 2 (hub): `ros2 launch domotica domotica.launch.py simular_sensores:=false`.

Terminal 3:

```bash
ros2 node list
ros2 topic echo /estado_casa_topic --once
ros2 param set /sensor_ambiente_nodo temperatura 25.0
sleep 10
ros2 param set /sensor_ambiente_nodo temperatura 17.0
sleep 10
```

Se comprobaron los seis nodos y el estado inicial (17 °C, 80 lux, presencia true, accesos cerrados). Luz y calefacción se encendieron mediante el servicio. A 25 °C la calefacción se apagó. En la primera prueba el segundo cambio devolvió `Node not found` porque se habían detenido los sensores con Ctrl+C. Tras reiniciar el launch de sensores se volvió a recibir EstadoCasa a 17 °C. En una segunda prueba completa se confirmó:

```text
Estado publicado: 25.0 C | 80.0 lux | Presencia: True | Accesos: []
calefaccion: OFF
SERVICIO OK: calefaccion: OFF
Estado publicado: 17.0 C | 80.0 lux | Presencia: True | Accesos: []
calefaccion: ON
SERVICIO OK: calefaccion: ON
```

La recuperación de publicación se verificó localmente. No se midió específicamente la duración sin publicaciones durante la interrupción. Esta prueba no equivale a comunicación entre dos equipos físicos.

### Fase 23. Evidencias

```bash
{
    echo "=== CONFIGURACION ROS 2 ==="
    echo "ROS_DOMAIN_ID=$ROS_DOMAIN_ID"
    echo "ROS_LOCALHOST_ONLY=$ROS_LOCALHOST_ONLY"
    echo "=== NODOS ACTIVOS ==="
    ros2 node list
    echo "=== TOPICS ==="
    ros2 topic list
    echo "=== ESTADO DE LA VIVIENDA ==="
    ros2 topic echo /estado_casa_topic --once
    echo "=== SERVICIO ==="
    ros2 service type /controlar_dispositivo
} | tee docs/capturas/04_verificacion_distribuida_local.txt
```

[Verificación distribuida local](capturas/04_verificacion_distribuida_local.txt). Archivo confirmado de 517 bytes. `git status --short` mostró `setup.py` modificado y los nuevos launch, script y evidencia. Commit, push y PR de esta rama pendientes.

### Fase 25. Plan para la prueba real con Lucía

Ambas: Ubuntu 22.04 y ROS 2 Humble, mismas definiciones de interfaces y revisión compatible del repositorio, conexión a una red privada común que permita comunicación entre clientes. Compilar y cargar los tres archivos de entorno anteriores en cada terminal. Comprobar `hostname -I`, `echo $ROS_DISTRO`, `echo $ROS_DOMAIN_ID` y `echo $ROS_LOCALHOST_ONLY`. Si falla el descubrimiento, comprobar conectividad entre IP de ambos equipos y multicast (`ros2 multicast receive` en uno y `ros2 multicast send` en el otro, si está disponible), middleware compatible y cortafuegos sin desactivarlo indiscriminadamente.

Natalia ejecuta `ros2 launch domotica sensores.launch.py`; Lucía ejecuta `ros2 launch domotica domotica.launch.py simular_sensores:=false`. En terminales adicionales de ambos equipos, con el mismo entorno, comprobar `ros2 node list`, `ros2 topic list` y `ros2 topic echo /estado_casa_topic --once`. Cambiar temperatura a 25 y 17 °C esperando 10 s entre cambios, verificar las acciones en el equipo de Lucía. Detener los sensores y observar si cesan los estados; reiniciarlos y verificar recuperación. Guardar evidencia identificando ambos equipos. No confundir la prueba local con la distribuida real.

### Reparto actualizado

- Natalia: programación de Partes 1 y 2 y preparación de Parte 3, pruebas locales y documentación.
- Lucía: extras opcionales a elegir, preferiblemente panel interactivo conectado a ROS 2, watchdog o consulta de estado.
- Ambas: después de integrar los extras, grabar al menos dos escenarios rosbag (solo `/ambiente_topic`, `/presencia_topic`, `/accesos_topic`), reproducirlos sin sensores vivos, validar la ejecución distribuida real, desconexión y recuperación, evidencias, memoria PDF (máximo 15 páginas), vídeo MP4 (máximo 5 minutos) y ZIP.

Puntos a revisar: aceptación de ROS 2 por el profesor, timeout real del servicio, sincronización tras reinicios independientes, restricciones de red y entorno de Lucía. No se han realizado todavía las grabaciones rosbag, la comunicación física ni los extras.
