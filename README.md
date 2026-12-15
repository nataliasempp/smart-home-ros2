# Casa inteligente con ROS 2

Trabajo final de **Sistemas Operativos de Robots**. Autoras: Natalia Sempere y Lucía Menéndez.

Sistema domótico simulado con **ROS 2 Humble** y Python (Ubuntu 22.04). Tres sensores (ambiente, presencia y accesos) publican sus lecturas. Un agregador las reúne en un único estado de la casa, y un controlador aplica las reglas de automatización llamando al servicio de los actuadores (luz, calefacción y alarma). El sistema se puede repartir entre dos ordenadores.

La documentación completa está en [docs/Memoria.md](docs/Memoria.md).

## Estructura

| Ruta | Contenido |
|---|---|
| `src/domotica_interfaces/` | Mensajes `Ambiente`, `Accesos`, `EstadoCasa` y servicios `ControlDispositivo`, `ConsultarEstado` |
| `src/domotica/domotica/` | Nodos: `sensor_ambiente`, `sensor_presencia`, `sensor_accesos`, `agregador`, `controlador`, `actuadores` y los extras `watchdog`, `web_bridge` |
| `src/domotica/config/reglas.yaml` | Umbrales `temp_min`, `temp_max`, `lux_min` |
| `src/domotica/launch/` | `domotica.launch.py` (todo, con el argumento `simular_sensores`) y `sensores.launch.py` (solo sensores) |
| `src/domotica/web/` | Panel web (extra) |
| `scripts/configurar_red.sh` | `ROS_DOMAIN_ID=42` y `ROS_LOCALHOST_ONLY=0` para la ejecución distribuida |
| `bags/` | Escenarios grabados: `escenario1_llegada`, `escenario2_intrusion` |
| `docs/` | Memoria, diarios de desarrollo, capturas y guion del vídeo |

## Compilar

```bash
cd smart-home-ros2
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
```

## Ejecutar en un solo ordenador

```bash
ros2 launch domotica domotica.launch.py
```

Forzar valores de los sensores en caliente:

```bash
ros2 param set /sensor_ambiente_nodo temperatura 25.0
ros2 param set /sensor_presencia_nodo presencia false
ros2 param set /sensor_accesos_nodo accesos_abiertos ventana_salon
```

## Ejecución distribuida (dos ordenadores)

En **todas** las terminales de las dos máquinas, cargar antes el entorno:

```bash
source /opt/ros/humble/setup.bash && source install/setup.bash && source scripts/configurar_red.sh
```

```bash
# Ordenador B (hub)
ros2 launch domotica domotica.launch.py simular_sensores:=false

# Ordenador A (sensores)
ros2 launch domotica sensores.launch.py
```

## Reproducir los escenarios grabados

```bash
ros2 launch domotica domotica.launch.py simular_sensores:=false
ros2 bag play bags/escenario1_llegada      # en otra terminal
ros2 bag play bags/escenario2_intrusion
```

## Extras

- **Watchdog:** avisa si no llega `EstadoCasa` en 12 s y publica `/sensores_conectados`.
- **Servicio `consultar_estado`:**
  ```bash
  ros2 service call /consultar_estado domotica_interfaces/srv/ConsultarEstado "{dispositivo: 'luz'}"
  ```
- **Panel web:** abrir `http://localhost:8080` en la máquina del hub.
