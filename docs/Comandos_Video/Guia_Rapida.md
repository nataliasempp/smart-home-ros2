# Guía rápida: conexión y vídeo

| | Quién | Terminales |
|---|---|---|
| 🟣 | **NATALIA**: hub (cerebro de la casa) | **N1** hub · **N2** comandos · **N3** gráficos y rosbag · navegador |
| 🟢 | **LUCÍA**: sensores | **L1** sensores · **L2** comandos |

> Sustituir `IP_NATALIA` e `IP_LUCIA` por las IPs reales (paso A3).
> 🎙 = frase breve para decir en el vídeo.

---

# PARTE A: CONECTARNOS (antes de grabar)

## A1. Misma WiFi
Las dos nos conectamos a la **misma WiFi**. Mejor el hotspot del móvil, porque eduroam suele bloquear la conexión entre portátiles.

## A2. 🟢 Lucía, solo la primera vez: preparar WSL
1. En Windows, crear el archivo `C:\Users\<usuario>\.wslconfig` con:
```ini
[wsl2]
networkingMode=mirrored
```
2. Abrir **PowerShell como administrador** y ejecutar:
```powershell
wsl --shutdown
Set-NetFirewallHyperVVMSetting -Name '{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}' -DefaultInboundAction Allow
```
3. Volver a abrir Ubuntu. Si Windows pregunta por el cortafuegos, pulsar **Permitir (red privada)**.

## A3. Actualizar, compilar y ver las IPs

### 🟣 NATALIA · N1
```bash
cd ~/Documentos/UC3M/Asignaturas/Sistemas/TrabajoFinal/smart-home-ros2
git pull
source /opt/ros/humble/setup.bash
colcon build --symlink-install
git log --oneline -1
hostname -I
```

### 🟢 LUCÍA · L1
```bash
cd ~/Proyecto_Domotica/smart-home-ros2
git checkout main && git pull
source /opt/ros/humble/setup.bash
colcon build --symlink-install
git log --oneline -1
hostname -I
```

✅ `git log` debe dar **el mismo commit** a las dos. Nos pasamos las IPs. La de Lucía debe ser 192.168.x.x, no 172.x.

## A4. Cargar el entorno en TODAS las terminales
Abrir las terminales (Natalia N1, N2 y N3; Lucía L1 y L2) y pegar en **cada una**:

### 🟣 NATALIA · N1, N2, N3
```bash
cd ~/Documentos/UC3M/Asignaturas/Sistemas/TrabajoFinal/smart-home-ros2
source /opt/ros/humble/setup.bash && source install/setup.bash && source scripts/configurar_red.sh
```

### 🟢 LUCÍA · L1, L2
```bash
cd ~/Proyecto_Domotica/smart-home-ros2
source /opt/ros/humble/setup.bash && source install/setup.bash && source scripts/configurar_red.sh
```

## A5. Ping (¿nos vemos en la red?)

### 🟣 NATALIA · N1
```bash
ping -c 3 10.118.16.123
sudo ufw status
```
Si `ufw` sale como **active**, ejecutar también:
```bash
sudo ufw allow from IP_LUCIA
```

### 🟢 LUCÍA · L1
```bash
ping -c 3 10.118.7.64 
```

## A6. ¿Se ve ROS 2? (primero 🟣 Natalia, luego 🟢 Lucía)

### 🟣 NATALIA · N1
```bash
ros2 multicast receive
```
### 🟢 LUCÍA · L1
```bash
ros2 multicast send
```
✅ Natalia ve `Received from ...`

### 🟣 NATALIA · N1
```bash
ros2 run demo_nodes_py listener
```
### 🟢 LUCÍA · L1
```bash
ros2 run demo_nodes_py talker
```
✅ Natalia ve `I heard: Hello World`. **Estamos conectadas.** `Ctrl+C` en las dos.

## A7. Grabar los 2 rosbag (antes del vídeo)

### 🟣 NATALIA · N1
```bash
ros2 launch domotica domotica.launch.py simular_sensores:=false
```
### 🟢 LUCÍA · L1
```bash
ros2 launch domotica sensores.launch.py
```

**Escenario 1: llegada con frío y ventana abierta**

🟢 LUCÍA · L2: dejar los valores iniciales
```bash
ros2 param set /sensor_ambiente_nodo temperatura 17.0; ros2 param set /sensor_ambiente_nodo luminosidad 80.0; ros2 param set /sensor_presencia_nodo presencia true; ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno
```
🟣 NATALIA · N2: empezar a grabar
```bash
mkdir -p bags && ros2 bag record -o bags/escenario1_llegada /ambiente_topic /presencia_topic /accesos_topic
```
🟢 LUCÍA · L2: lanzar el escenario (tarda unos 50 s)
```bash
sleep 10; ros2 param set /sensor_accesos_nodo accesos_abiertos ventana_salon; sleep 10; ros2 param set /sensor_ambiente_nodo temperatura 25.0; sleep 10; ros2 param set /sensor_ambiente_nodo luminosidad 300.0; sleep 10; ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno; sleep 10
```
🟣 NATALIA · N2: cuando termine, pulsar `Ctrl+C`.

**Escenario 2: casa vacía e intrusión**

🟢 LUCÍA · L2: dejar los valores iniciales
```bash
ros2 param set /sensor_ambiente_nodo temperatura 17.0; ros2 param set /sensor_ambiente_nodo luminosidad 80.0; ros2 param set /sensor_presencia_nodo presencia true; ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno
```
🟣 NATALIA · N2: empezar a grabar
```bash
ros2 bag record -o bags/escenario2_intrusion /ambiente_topic /presencia_topic /accesos_topic
```
🟢 LUCÍA · L2: lanzar el escenario
```bash
sleep 10; ros2 param set /sensor_presencia_nodo presencia false; sleep 10; ros2 param set /sensor_accesos_nodo accesos_abiertos puerta_principal; sleep 10; ros2 param set /sensor_presencia_nodo presencia true; sleep 10; ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno; sleep 10
```
🟣 NATALIA · N2: `Ctrl+C`, y después comprobar:
```bash
ros2 bag info bags/escenario1_llegada && ros2 bag info bags/escenario2_intrusion
```
Cerrar todo con `Ctrl+C` (N1 y L1). **Listas para grabar.**

---

# PARTE B: EL VÍDEO (máx. 5 min)

## B1. Arrancar el sistema
🎙 *"Lucía es el ordenador de los sensores y Natalia el hub con la inteligencia. En ROS 2 no hay roscore: nos encontramos por la red con el mismo ROS_DOMAIN_ID."*

### 🟣 NATALIA · N1
```bash
ros2 launch domotica domotica.launch.py simular_sensores:=false
```
### 🟢 LUCÍA · L1
```bash
ros2 launch domotica sensores.launch.py
```
✅ En N1 salen los estados de la casa, `luz: ON` y `calefaccion: ON`.

## B2. Comprobar la conexión
🎙 *"Cada una ve los nodos de la otra. Lucía recibe el estado que publica el agregador de Natalia."*

### 🟢 LUCÍA · L2
```bash
ros2 node list
```
```bash
ros2 topic echo /estado_casa_topic --once
```
### 🟣 NATALIA · N2
```bash
ros2 node list
```
```bash
ros2 topic hz /ambiente_topic
```
(`Ctrl+C` tras unos segundos)
```bash
ros2 param get /controlador_nodo temp_min
```
### 🟣 NATALIA · N3
```bash
ros2 run rqt_graph rqt_graph
```
🎙 *"Este es el grafo: tres sensores, el agregador, el controlador y los actuadores con su servicio."*

## B3. Reglas y servicio
🎙 *"Lucía cambia los sensores y el controlador de Natalia decide y llama al servicio de los actuadores, solo cuando algo cambia."*

### 🟢 LUCÍA · L2: un comando cada vez, esperando unos 10 s
```bash
ros2 param set /sensor_accesos_nodo accesos_abiertos ventana_salon
```
🎙 *"Calefacción encendida con la ventana abierta: aviso de ahorro."*
```bash
ros2 param set /sensor_ambiente_nodo temperatura 25.0
```
🎙 *"Supera los 24 grados: se apaga la calefacción."*
```bash
ros2 param set /sensor_presencia_nodo presencia false
```
🎙 *"No hay nadie y la ventana está abierta: se apaga la luz y salta la alarma."*
```bash
ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno
```
🎙 *"Se cierra todo: se desactiva la alarma."*
```bash
ros2 param set /sensor_presencia_nodo presencia true
```

### 🟣 NATALIA · N2
```bash
ros2 service call /controlar_dispositivo domotica_interfaces/srv/ControlDispositivo "{dispositivo: 'television', encender: true}"
```
🎙 *"Si el dispositivo no existe, el servicio devuelve exito = false."*

## B4. Rosbag
🎙 *"Apagamos los sensores y reproducimos un escenario grabado: el controlador reacciona igual."*

### 🟢 LUCÍA · L1
`Ctrl+C`

### 🟣 NATALIA · N1
`Ctrl+C`, y relanzar:
```bash
ros2 launch domotica domotica.launch.py simular_sensores:=false
```
### 🟣 NATALIA · N3 (cerrar antes rqt_graph)
```bash
ros2 bag play bags/escenario1_llegada
```

## B5. Extras

**Watchdog**

🎙 *"Extra 1, el watchdog: sin datos durante 12 segundos avisa de que los sensores no responden."* (Esperar el aviso en N1.)

### 🟢 LUCÍA · L1
```bash
ros2 launch domotica sensores.launch.py
```
🎙 *"Al volver los sensores, el watchdog detecta que se ha recuperado la comunicación."*

**Servicio de consulta**

🎙 *"Extra 2: un segundo servicio para consultar el estado de un dispositivo, llamado desde el ordenador de Lucía."*

### 🟢 LUCÍA · L2
```bash
ros2 service call /consultar_estado domotica_interfaces/srv/ConsultarEstado "{dispositivo: 'luz'}"
```
```bash
ros2 service call /consultar_estado domotica_interfaces/srv/ConsultarEstado "{dispositivo: 'television'}"
```

**Panel web**

🎙 *"Extra 3: un panel web con los datos reales. Al pulsar un escenario cambia los sensores de Lucía por la red; las reglas siguen en el controlador."*

### 🟣 NATALIA · navegador
```
http://localhost:8080
```
Pulsar los escenarios **Intrusión** y luego **Llegada**.

**Desconexión**

🎙 *"Si se apaga el ordenador de los sensores, el controlador mantiene el último estado. Sin el watchdog nadie se enteraría; una casa real debería avisar al usuario."*

### 🟢 LUCÍA · L1
`Ctrl+C`

(Se ve el aviso en N1 y la web pasa a desconectado.)

## B6. Cierre
🎙 *"Sensores en un ordenador, inteligencia en otro, comunicación con ROS 2, y como extras vigilancia, consulta y web."*
