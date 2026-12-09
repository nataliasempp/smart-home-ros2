# Diario de desarrollo: Casa inteligente con ROS

**Equipo:** Natalia y Lucía  
**Inicio:** 9 de diciembre de 2026  
**Lenguaje:** Python  
**Entorno previsto:** ROS 2 Humble (pendiente de confirmación por el profesor).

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
- [ ] Preparar repositorio compartido.
- [ ] Implementar sensores y agregador (Natalia).
- [ ] Implementar controlador y actuadores (Lucía, reparto propuesto).
- [ ] Integrar y probar el sistema juntas.
- [ ] Grabar y reproducir escenarios.
- [ ] Probar ejecución distribuida.
- [ ] Seleccionar extras.
- [ ] Preparar memoria, vídeo y ZIP.
