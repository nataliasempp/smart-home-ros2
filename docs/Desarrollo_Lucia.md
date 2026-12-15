# Diario de desarrollo: Casa inteligente con ROS — Lucía

**Equipo:** Natalia y Lucía  
**Responsable de estas anotaciones:** Lucía  
**Fecha de inicio y última actualización:** 14/12/2026  
**Lenguaje:** Python  
**Entorno:** Ubuntu 22.04.5 LTS, ROS 2 Humble, WSL 2 y Visual Studio Code.

Documento complementario a [Desarrollo_domostica.md](Desarrollo_domostica.md). Se registran únicamente como completadas las actividades cuya realización se ha confirmado. La aceptación académica de ROS 2 queda por confirmar.

## 1. Revisión del proyecto y decisión sobre el entorno

**Fecha:** 14/12/2026  
**Estado:** Completado.

### Objetivo y justificación

Se revisaron el enunciado y las guías de Natalia. Inicialmente se valoró reproducir el sistema en ROS 1 Noetic para comparar ambas distribuciones. Tras hablar con Natalia, se acordó continuar sobre su implementación de ROS 2 Humble para evitar duplicar trabajo y dedicar el esfuerzo a nuevas funcionalidades.

La instalación anterior de Ubuntu 20.04 y ROS 1 se conserva. Se decide instalar Ubuntu 22.04 en paralelo mediante WSL 2.

### Comprobación del almacenamiento

Comandos utilizados en Ubuntu:

```bash
wsl.exe -l -v
df -h /
du -sh ~/catkin_ws
du -sh /opt/ros
```

Resultados reales (extractos):

```text
NAME      STATE    VERSION
Ubuntu    Running  2

Filesystem      Size  Used Avail Use% Mounted on
/dev/sdd       1007G  7.1G  949G   1% /
2.3M    /home/luciamen/catkin_ws
415M    /opt/ros
```

En PowerShell:

```powershell
Get-PSDrive C
```

Resultado real (extracto):

```text
Name    Used (GB)    Free (GB)
C          141,95       800,84
```

### Interpretación

El espacio libre del disco de Windows permite mantener ambos entornos. Los 949G de Ubuntu corresponden al espacio disponible del sistema de archivos virtual, no al espacio libre físico de Windows. Los 7.1G representan el uso interno de Ubuntu, no necesariamente el tamaño del archivo VHDX.

## 2. Instalación de Ubuntu 22.04 en WSL 2

**Fecha:** 14/12/2026  
**Estado:** Completado y verificado.

### Comandos ejecutados

Desde PowerShell:

```powershell
wsl --list --online
wsl --install -d Ubuntu-22.04
```

Se seleccionó Ubuntu-22.04 por su compatibilidad con ROS 2 Humble. Se creó el usuario de Linux `luciamen`. No se registran contraseñas.

Desde el nuevo Ubuntu:

```bash
lsb_release -a
wsl.exe -l -v
```

### Resultados reales

```text
No LSB modules are available.
Distributor ID: Ubuntu
Description:    Ubuntu 22.04.5 LTS
Release:        22.04
Codename:       jammy
```

```text
  NAME            STATE           VERSION
* Ubuntu          Running         2
  Ubuntu-22.04    Running         2
```

### Conclusión

Se confirma que ambas distribuciones están registradas en WSL 2 y que Ubuntu 22.04.5 LTS está operativo. La distribución anterior permanece como predeterminada.

## 3. Actualización del sistema e instalación de ROS 2 Humble

**Fecha:** 14/12/2026  
**Estado:** Entorno operativo; no se conservó el registro completo de instalación.

### Objetivo

Preparar un entorno compatible con el proyecto de Natalia. Se eligió ROS 2 Desktop para disponer también de herramientas gráficas de desarrollo y diagnóstico.

### Preparación del sistema

Se indicó la siguiente secuencia de actualización, cuya finalización fue comunicada por Lucía:

```bash
cd ~
pwd
sudo apt update
sudo apt upgrade -y
```

### Procedimiento de instalación seguido como guía

Los siguientes comandos corresponden a la guía de instalación utilizada durante la sesión. No se dispone de las salidas literales de cada uno, por lo que no se consideran pruebas individuales de ejecución.

```bash
locale
sudo apt install locales -y
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
export LANG=en_US.UTF-8
sudo apt install software-properties-common -y
sudo add-apt-repository universe
sudo apt install curl -y
export ROS_APT_SOURCE_VERSION=$(curl -s https://api.github.com/repos/ros-infrastructure/ros-apt-source/releases/latest | grep -F "tag_name" | awk -F\" '{print $4}')
curl -L -o /tmp/ros2-apt-source.deb "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${ROS_APT_SOURCE_VERSION}/ros2-apt-source_${ROS_APT_SOURCE_VERSION}.$(. /etc/os-release && echo $VERSION_CODENAME)_all.deb"
sudo dpkg -i /tmp/ros2-apt-source.deb
sudo apt update
sudo apt install ros-humble-desktop -y
sudo apt install ros-dev-tools git -y
```

La configuración UTF-8 permite interpretar caracteres correctamente; Universe y el repositorio de ROS proporcionan paquetes y dependencias; Git permite colaborar y Colcon construir el workspace.

## 4. Configuración de Visual Studio Code y verificación del entorno

**Fecha:** 14/12/2026  
**Estado:** Completado; comunicación entre nodos aún pendiente de probar.

### Procedimiento

Se abrió Visual Studio Code y se seleccionó `WSL: Connect to WSL using Distro` mediante la paleta de comandos (`Ctrl + Shift + P`). Se eligió `Ubuntu-22.04` para trabajar sin entrar en la distribución anterior.

### Comandos ejecutados

```bash
lsb_release -a
echo $ROS_DISTRO
git --version
python3 --version
which colcon
```

### Resultados reales

```text
No LSB modules are available.
Distributor ID: Ubuntu
Description:    Ubuntu 22.04.5 LTS
Release:        22.04
Codename:       jammy

git version 2.34.1
Python 3.10.12
/usr/bin/colcon
```

### Incidencia y resolución

Inicialmente `echo $ROS_DISTRO` devolvió una línea vacía. Se cargó el entorno y se comprobó nuevamente:

```bash
source /opt/ros/humble/setup.bash
echo $ROS_DISTRO
```

Resultado real:

```text
humble
```

Para cargar el entorno automáticamente en nuevas terminales Bash, sin duplicar la línea:

```bash
grep -qxF 'source /opt/ros/humble/setup.bash' ~/.bashrc || echo 'source /opt/ros/humble/setup.bash' >> ~/.bashrc
```

### Interpretación

| Herramienta | Resultado | Finalidad |
|---|---|---|
| Ubuntu | 22.04.5 LTS | Sistema operativo |
| WSL | 2 | Entorno Linux sobre Windows |
| ROS 2 | Humble | Comunicación entre nodos |
| Python | 3.10.12 | Desarrollo de nodos |
| Git | 2.34.1 | Control de versiones |
| Colcon | /usr/bin/colcon | Construcción del workspace |

Se confirma que las herramientas están disponibles y que el entorno Humble se carga. Esto no sustituye una prueba funcional de comunicación ni verifica por sí solo todos los paquetes de Desktop.

## 5. Descarga del repositorio compartido

**Fecha:** 14/12/2026  
**Estado:** Completado.

### Objetivo y justificación

Obtener una copia local del trabajo de Natalia con su historial Git. El proyecto se guarda en el sistema de archivos Linux, dentro de una carpeta independiente de las prácticas anteriores.

### Comandos ejecutados

```bash
cd ~
mkdir -p Proyecto_Domotica
cd Proyecto_Domotica
git clone https://github.com/nataliasempp/smart-home-ros2.git
ls
```

### Resultados reales

```text
Cloning into 'smart-home-ros2'...
remote: Enumerating objects: 108, done.
remote: Counting objects: 100% (108/108), done.
remote: Compressing objects: 100% (73/73), done.
remote: Total 108 (delta 32), reused 93 (delta 23), pack-reused 0 (from 0)
Receiving objects: 100% (108/108), 258.82 KiB | 1.07 MiB/s, done.
Resolving deltas: 100% (32/32), done.
```

```text
smart-home-ros2
```

### Incidencia y resolución

Al consultar las ramas desde la carpeta superior `Proyecto_Domotica` se obtuvo:

```text
fatal: not a git repository (or any of the parent directories): .git
```

La carpeta actual no era la raíz del repositorio. Se solucionó entrando en ella:

```bash
cd smart-home-ros2
ls
git branch -a
```

Resultado:

```text
README.md  docs  scripts  src
* main
  remotes/origin/HEAD -> origin/main
  remotes/origin/ejecucion-distribuida
  remotes/origin/main
  remotes/origin/sensores
  remotes/origin/servicios-actuadores
```

Ruta de trabajo: `~/Proyecto_Domotica/smart-home-ros2`.

## 6. Revisión de la versión y estructura del proyecto

**Fecha:** 14/12/2026  
**Estado:** Completado.

### Comandos ejecutados

```bash
git log --oneline -10
find src -type f | sort
code .
```

### Historial real de Git

```text
fedf494 (HEAD -> main, origin/main, origin/HEAD) Create Guia_completa_Natalia_Lucia.html
d99fae6 Merge pull request #3 from nataliasempp/ejecucion-distribuida
8d86fb3 (origin/ejecucion-distribuida) Parte 3: preparación de la ejecución distribuida
2385c60 Integración de la Parte 2: servicios y actuadores
6105c36 (origin/servicios-actuadores) Parte 2: integración de servicios y validación del sistema domótico
f943064 Implementación del nodo de actuadores y servidor del servicio
a4dd673 Merge pull request #1 from nataliasempp/sensores
f6cec6c (origin/sensores) Parte 1: controlador, reglas de automatización y grafo de nodos
06385bb Complete sensor subsystem and validate launch integration
7c6576c Implement and test house state aggregator
```

### Archivos de código fuente observados

```text
src/domotica/config/reglas.yaml
src/domotica/domotica/__init__.py
src/domotica/domotica/actuadores.py
src/domotica/domotica/agregador.py
src/domotica/domotica/controlador.py
src/domotica/domotica/sensor_accesos.py
src/domotica/domotica/sensor_ambiente.py
src/domotica/domotica/sensor_presencia.py
src/domotica/launch/domotica.launch.py
src/domotica/launch/sensores.launch.py
src/domotica/package.xml
src/domotica/resource/domotica
src/domotica/setup.cfg
src/domotica/setup.py
src/domotica/test/test_copyright.py
src/domotica/test/test_flake8.py
src/domotica/test/test_pep257.py
src/domotica_interfaces/CMakeLists.txt
src/domotica_interfaces/msg/Accesos.msg
src/domotica_interfaces/msg/Ambiente.msg
src/domotica_interfaces/msg/EstadoCasa.msg
src/domotica_interfaces/package.xml
src/domotica_interfaces/srv/ControlDispositivo.srv
```

### Interpretación y conclusión

El commit de referencia descargado es `fedf494`. Se confirma que la preparación distribuida fue fusionada en `main` mediante `d99fae6`. Esto acredita la integración del código, pero no una prueba física entre portátiles.

El paquete `domotica` contiene los seis programas, la configuración, los launchers y los archivos de instalación. `domotica_interfaces` contiene tres mensajes propios y un servicio. La separación permite generar las interfaces independientemente de los nodos Python que las utilizan.

## 7. Compilación y ejecución de la base de Natalia

**Estado:** Pendiente de aportar resultados.

### Objetivo

Verificar que el proyecto original compila y funciona en el ordenador de Lucía antes de introducir ampliaciones.

### Comandos previstos (todavía no confirmados)

```bash
cd ~/Proyecto_Domotica/smart-home-ros2
source /opt/ros/humble/setup.bash
colcon list
rosdep --version
# Solo si rosdep no está inicializado:
sudo rosdep init
rosdep update
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
ros2 launch domotica domotica.launch.py simular_sensores:=true
```

En otra terminal, con el entorno del workspace cargado:

```bash
cd ~/Proyecto_Domotica/smart-home-ros2
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 node list
ros2 topic list
ros2 topic echo /estado_casa_topic --once
```

### Resultados reales

Pendientes. Añadir la salida de compilación, lista de nodos, estado de la casa y posibles incidencias cuando se realicen las pruebas.

![Compilación correcta de los paquetes](capturas_lucia/08_compilacion.png)

*Figura 8. Compilación satisfactoria de los paquetes domotica y domotica_interfaces mediante colcon.*
## 8. Plan de ampliaciones de Lucía

**Estado:** Propuesta pendiente de ejecución.

- Watchdog: detectar ausencia de mensajes EstadoCasa y recuperación.
- Servicio consultar_estado: conocer el estado almacenado por los actuadores.
- Panel web: visualizar datos reales de ROS 2 y controlar parámetros de sensores.
- Escenarios preconfigurados e historial de eventos: facilitar pruebas reproducibles.

La interfaz no duplicará las reglas de automatización del controlador. El alcance definitivo se acordará con Natalia.

## 9. Registro de evidencias

Guardar las capturas en `docs/capturas_lucia/`. Los nombres siguientes son propuestos; no indican que las imágenes ya existan. Se pueden repetir las comprobaciones para obtener evidencias, identificándolas como verificaciones posteriores cuando corresponda.

| Archivo propuesto | Evidencia | Estado |
|---|---|---|
| 01_almacenamiento.png | Espacio libre en Windows | Pendiente de archivar |
| 02_distribuciones_wsl.png | Dos Ubuntu registrados en WSL 2 | Pendiente de archivar |
| 03_entorno_ros2.png | Ubuntu, Humble, Python, Git y Colcon | Pendiente de archivar |
| 04_clonacion.png | Resultado de Git clone, si se conserva la terminal | Pendiente de archivar |
| 05_repositorio_ramas.png | Ramas y commit de referencia | Pendiente de archivar |
| 06_estructura_vscode.png | Estructura del proyecto abierto | Pendiente de archivar |
| 07_compilacion.png | Resultado real de Colcon | Pendiente de ejecutar |
| 08_nodos_activos.png | Lista de los seis nodos | Pendiente de ejecutar |
| 09_estado_casa.png | Mensaje EstadoCasa recibido | Pendiente de ejecutar |

## 10. Seguimiento

- [x] Revisar las guías de Natalia y acordar continuar en ROS 2.
- [x] Conservar Ubuntu anterior e instalar Ubuntu 22.04 en paralelo.
- [x] Verificar ROS 2 Humble, Python, Git y Colcon.
- [x] Conectar VS Code a Ubuntu 22.04.
- [x] Clonar el repositorio y revisar ramas, historial y archivos.
- [ ] Crear rama de desarrollo extras-lucia y registrar este diario.
- [ ] Verificar dependencias, compilación y ejecución original.
- [ ] Estudiar el código de los nodos.
- [ ] Desarrollar y probar watchdog.
- [ ] Desarrollar y probar servicio de consulta.
- [ ] Desarrollar panel web, controles, escenarios e historial según alcance acordado.
- [ ] Integrar cambios con Natalia.
- [ ] Grabar y reproducir dos escenarios con rosbag.
- [ ] Verificar comunicación real entre ordenadores y desconexión.
- [ ] Confirmar aceptación académica de ROS 2.
- [ ] Preparar memoria, vídeo y ZIP de entrega.
