# Comandos de Lucía

## PowerShell: activar la red reflejada de WSL (una sola vez)

Contenido de `%USERPROFILE%\.wslconfig`:

```ini
[wsl2]
networkingMode=mirrored
```

```powershell
wsl --shutdown
```

## L1: actualizar, compilar y consultar la IP

> Espera a que Natalia termine también la compilación; comparad el commit antes de seguir.

```bash
cd ~/Proyecto_Domotica/smart-home-ros2
git checkout main && git pull
source /opt/ros/humble/setup.bash
colcon build --symlink-install
git log --oneline -1
hostname -I
```

## L1 y L2: cargar el entorno en cada terminal

> Hazlo después de compilar y en cada terminal que vayas a usar.

```bash
cd ~/Proyecto_Domotica/smart-home-ros2
source /opt/ros/humble/setup.bash && source install/setup.bash && source scripts/configurar_red.sh
```

## L1: comprobar conectividad

> Espera a que Natalia te pase la IP de su Wi-Fi. Si el ping falla, parad aquí y revisad la red antes de probar ROS 2.

```bash
read -r -p "IP de Natalia: " IP_NATALIA
ping -c 3 "$172.20.10.9"
```

## L1: probar multicast

> Espera a que Natalia avise que `ros2 multicast receive` está ejecutándose; luego envía.
> Cuando Natalia confirme la recepción, detén el receptor con Ctrl+C si sigue activo.

```bash
ros2 multicast send
```

## L1: probar el talker

> Espera a que Natalia inicie `ros2 run demo_nodes_py listener`; después ejecuta el talker.
> Cuando Natalia confirme que recibe mensajes, detén talker y listener con Ctrl+C.

```bash
ros2 run demo_nodes_py talker
```

## L1: arrancar sensores

> Espera a que Natalia arranque el hub. Ejecuta los sensores en L1 y deja esa terminal abierta.

```bash
ros2 launch domotica sensores.launch.py
```

## L2: preparar escenario 1

> Deja estos valores iniciales y avisa a Natalia. No empieces la secuencia siguiente hasta que confirme que está grabando el escenario 1.

```bash
ros2 param set /sensor_ambiente_nodo temperatura 17.0
ros2 param set /sensor_ambiente_nodo luminosidad 80.0
ros2 param set /sensor_presencia_nodo presencia true
ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno
```

```bash
sleep 10
ros2 param set /sensor_accesos_nodo accesos_abiertos ventana_salon
sleep 10
ros2 param set /sensor_ambiente_nodo temperatura 25.0
sleep 10
ros2 param set /sensor_ambiente_nodo luminosidad 300.0
sleep 10
ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno
sleep 10
```

## L2: preparar escenario 2

> Cuando termine el escenario 1, avisa a Natalia. Espera a que inicie la grabación del escenario 2 antes de ejecutar la secuencia.

```bash
ros2 param set /sensor_ambiente_nodo temperatura 17.0
ros2 param set /sensor_ambiente_nodo luminosidad 80.0
ros2 param set /sensor_presencia_nodo presencia true
ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno
```

```bash
sleep 10
ros2 param set /sensor_presencia_nodo presencia false
sleep 10
ros2 param set /sensor_accesos_nodo accesos_abiertos puerta_principal
sleep 10
ros2 param set /sensor_presencia_nodo presencia true
sleep 10
ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno
sleep 10
```

## L2: comprobar nodos y estado

> Hazlo cuando Natalia confirme que el hub está activo y los sensores estén ejecutándose.

```bash
ros2 node list
ros2 topic echo /estado_casa_topic --once
```

## L2: cambiar sensores durante la demostración

> Ejecuta un comando cada vez; espera unos 10 segundos y la confirmación de Natalia antes del siguiente.

```bash
ros2 param set /sensor_accesos_nodo accesos_abiertos ventana_salon
ros2 param set /sensor_ambiente_nodo temperatura 25.0
ros2 param set /sensor_presencia_nodo presencia false
ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno
ros2 param set /sensor_presencia_nodo presencia true
```

## L1: reiniciar sensores para probar el watchdog

> Espera a que Natalia confirme que el hub está activo; luego inicia los sensores y espera el aviso de recuperación.

```bash
ros2 launch domotica sensores.launch.py
```

## L2: consultar el estado de dispositivos

> Espera a que Natalia confirme que el sistema está arrancado y el servicio disponible.

```bash
ros2 service call /consultar_estado domotica_interfaces/srv/ConsultarEstado "{dispositivo: 'luz'}"
ros2 service call /consultar_estado domotica_interfaces/srv/ConsultarEstado "{dispositivo: 'television'}"
```
