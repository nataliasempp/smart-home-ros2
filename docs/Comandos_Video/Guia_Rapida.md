# Guía rápida: conexión y vídeo

| | Quién | Terminales |
|---|---|---|
| 🟣 | **NATALIA**: hub (cerebro de la casa) | **N1** hub · **N2** comandos · **N3** gráficos y rosbag · navegador |
| 🟢 | **LUCÍA**: sensores | **L1** sensores · **L2** comandos |

> IPs (hotspot del iPhone): **Natalia = 172.20.10.9** · **Lucía = 172.20.10.2**. Si cambian, comprobar con `hostname -I`.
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
2. Abrir **PowerShell como administrador** (botón derecho → *Ejecutar como administrador*; la ventana debe poner "Administrador" arriba) y ejecutar:
```powershell
wsl --shutdown
Set-NetFirewallHyperVVMSetting -Name '{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}' -DefaultInboundAction Allow
Get-NetConnectionProfile
```
Si en `NetworkCategory` sale **Public**, cambiar la WiFi a privada (en `InterfaceAlias` poner el nombre exacto que salga, por ejemplo `Wi-Fi`):
```powershell
Set-NetConnectionProfile -InterfaceAlias "Wi-Fi" -NetworkCategory Private
```
✅ Comprobar que el cortafuegos de WSL ya deja entrar:
```powershell
Get-NetFirewallHyperVVMSetting -PolicyStore ActiveStore -Name '{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}' | Format-List DefaultInboundAction
```
Debe salir **`DefaultInboundAction : Allow`**. Si sigue en **Block**, añadir una regla explícita:
```powershell
New-NetFirewallHyperVRule -Name ROS2-DDS -DisplayName "ROS2 DDS" -Direction Inbound -VMCreatorId '{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}' -Protocol UDP -Action Allow
```
3. Abrir también el **Firewall de Windows** (en la misma PowerShell de administrador). Si no se hace, a Lucía le llega el ping de Natalia pero no al revés:
```powershell
New-NetFirewallRule -DisplayName "Ping entrada" -Direction Inbound -Protocol ICMPv4 -IcmpType 8 -Action Allow
New-NetFirewallRule -DisplayName "ROS2 DDS" -Direction Inbound -Protocol UDP -RemoteAddress LocalSubnet -Action Allow
```
4. Volver a abrir Ubuntu y comprobar que la red mirrored está activa:
```bash
wslinfo --networking-mode
hostname -I
```
Debe salir **`mirrored`** y la misma IP que tiene Windows en el hotspot (172.20.10.x en el iPhone), no una IP interna de WSL. Si Windows pregunta por el cortafuegos, pulsar **Permitir (red privada)**.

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

✅ `git log` debe dar **el mismo commit** a las dos. Nos pasamos las IPs. La de Lucía en Ubuntu debe ser la misma que en Windows (172.20.10.x en el hotspot del iPhone).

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

## A5. Comprobar la red (en este orden)

> Antes de nada: en todas las terminales tiene que estar cargado el entorno del paso A4. Si no, no se usa `ROS_DOMAIN_ID=42` y no nos vemos aunque la red funcione.

### Paso 1 · 🟢 LUCÍA · L1: ¿WSL está en modo mirrored?
```bash
wslinfo --networking-mode
```
```bash
hostname -I
```
✅ Debe salir `mirrored` y la IP **172.20.10.2**, la misma que tiene Windows.
❌ Si sale `nat` o una IP distinta, el `.wslconfig` no se está aplicando (repetir A2). Si `wslinfo` no existe, ejecutar `wsl --update` en PowerShell.

### Paso 2 · Ping en los dos sentidos

🟣 NATALIA · N1
```bash
ping -c 3 172.20.10.2
```
```bash
sudo ufw status
```
Si `ufw` sale como **active**:
```bash
sudo ufw allow from 172.20.10.2
```

🟢 LUCÍA · L1
```bash
ping -c 3 172.20.10.9
```
✅ Las dos reciben respuesta (`3 received`).
❌ Si falla: no estamos en el mismo hotspot, o hay un cortafuegos bloqueando (ufw de Natalia, o el de Windows de Lucía: ver A2).

## A6. ¿Se ve ROS 2?

### Paso 3 · Multicast: Lucía → Natalia

🟣 NATALIA · N1
```bash
ros2 multicast receive
```
🟢 LUCÍA · L1
```bash
ros2 multicast send
```
✅ Natalia ve `Received from 172.20.10.2`.

### Paso 4 · Multicast al revés: Natalia → Lucía

🟢 LUCÍA · L1
```bash
ros2 multicast receive
```
🟣 NATALIA · N1
```bash
ros2 multicast send
```
✅ Lucía ve `Received from 172.20.10.9`.

### Paso 5 · Talker / listener

🟣 NATALIA · N1
```bash
ros2 run demo_nodes_py listener
```
🟢 LUCÍA · L1
```bash
ros2 run demo_nodes_py talker
```
✅ Natalia ve `I heard: Hello World`. **Estamos conectadas.** `Ctrl+C` en las dos y seguir en A7.

### Si algo falla

| Qué pasa | Qué hacer |
|---|---|
| Falla el ping | Mismo hotspot. Lucía: cortafuegos en `Allow` y red privada (A2). Natalia: `sudo ufw allow from 172.20.10.2`. |
| Natalia → Lucía falla, pero Lucía → Natalia va | Es el Firewall de Windows de Lucía: crear las reglas "Ping entrada" y "ROS2 DDS" (A2, punto 3). Si tiene un antivirus con cortafuegos propio (McAfee, Norton…), desactivarlo para la prueba. |
| El ping va, pero el multicast no | El hotspot del iPhone puede bloquear el multicast. Usar el **plan B (Discovery Server)** del Anexo de General.md, que conecta los nodos por IP directa. |
| El multicast va, pero el talker/listener no | Comprobar en las dos `echo $ROS_DOMAIN_ID` (debe ser 42) y `echo $ROS_LOCALHOST_ONLY` (debe ser 0). Después `ros2 daemon stop && ros2 daemon start`. |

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

> Todos los extras **se ejecutan en el hub de Natalia** (watchdog, servicio de consulta y web). Lucía provoca los cambios desde su ordenador y Natalia enseña la reacción.
> Cada extra tiene: ▶️ **funciona**, 💥 **simular fallo** y 🔧 **si no sale lo esperado**.

### 0 · Punto de partida (las dos)

🟣 **NATALIA · N1:** hub en marcha
```bash
ros2 launch domotica domotica.launch.py simular_sensores:=false
```
🟣 **NATALIA · N2:** limpiar la caché de ROS 2 y comprobar los nodos
```bash
ros2 daemon stop; ros2 daemon start
```
```bash
ros2 node list
```
✅ Tienen que salir `/actuadores_nodo`, `/agregador_nodo`, `/controlador_nodo`, `/watchdog_nodo` y `/web_bridge_nodo` (más los 3 sensores si Lucía los tiene encendidos).

🟢 **LUCÍA · L2:** lo mismo
```bash
ros2 daemon stop; ros2 daemon start
```

---

### Extra 1 · Watchdog (vigilante de sensores)
**Qué es:** `watchdog_nodo` escucha `/estado_casa_topic`. Si pasan **12 s** sin recibir ningún estado, avisa de que los sensores no responden. Cuando vuelven, avisa de que se ha recuperado la comunicación. Publica `true`/`false` en `/sensores_conectados`, que es lo que usa la web.

🟣 **NATALIA · N2:** dejar abierto el estado de la conexión
```bash
ros2 topic echo /sensores_conectados std_msgs/msg/Bool
```

▶️ **Funciona**

🟢 **LUCÍA · L1:**
```bash
ros2 launch domotica sensores.launch.py
```
🟣 **NATALIA:** en N1 sale `Comunicacion con los sensores establecida` y en N2 `data: true`.
🎙 *Natalia: "Extra 1, el watchdog. Vigila que lleguen datos de los sensores y publica si hay conexión."*

💥 **Simular fallo A: se apagan los sensores**

🟢 **LUCÍA · L1:** `Ctrl+C`

🟣 **NATALIA:** a los 12 s sale en N1 `Sensores desconectados: No se recibe EstadoCasa` y en N2 `data: false`.
🎙 *Lucía: "Apago mis sensores y, a los 12 segundos, el hub avisa de que no responden."*

💥 **Simular fallo B: se corta la red** (opcional, más realista)

🟢 **LUCÍA:** con los sensores encendidos, **desconectar la WiFi** de Windows. Esperar el aviso en N1 de Natalia y volver a conectarla.

🟣 **NATALIA:** primero sale el aviso de desconexión y, al volver la WiFi, el de comunicación establecida. La recuperación puede tardar unos segundos.

🟢 **LUCÍA · L1:** volver a encender los sensores para seguir
```bash
ros2 launch domotica sensores.launch.py
```

🔧 Si en N2 sale `Could not determine the type`: el echo tiene que llevar `std_msgs/msg/Bool` al final, como arriba. Si aun así no sale nada, comprobar que N1 sigue corriendo y que `echo $ROS_DOMAIN_ID` da `42` en N1 y en N2.

`Ctrl+C` en N2 al terminar.

---

### Extra 2 · Servicio `consultar_estado`
**Qué es:** un segundo servicio de `actuadores_nodo`. A diferencia de `controlar_dispositivo`, **no cambia nada**: solo responde si luz, calefacción o alarma están ON u OFF. Si el dispositivo no existe, devuelve `exito=False`.

▶️ **Funciona**

🟣 **NATALIA · N2:** consulta desde el hub
```bash
ros2 service call /consultar_estado domotica_interfaces/srv/ConsultarEstado "{dispositivo: 'calefaccion'}"
```
🎙 *Natalia: "Extra 2, un segundo servicio que consulta el estado de un dispositivo sin modificarlo."*

🟢 **LUCÍA · L2:** la misma consulta desde el otro ordenador, por la red
```bash
ros2 service call /consultar_estado domotica_interfaces/srv/ConsultarEstado "{dispositivo: 'luz'}"
```
🎙 *Lucía: "Y funciona igual desde mi ordenador."*

💥 **Simular fallo A: un dispositivo que no existe**

🟢 **LUCÍA · L2:**
```bash
ros2 service call /consultar_estado domotica_interfaces/srv/ConsultarEstado "{dispositivo: 'television'}"
```
✅ Devuelve `exito=False, estado='Dispositivo desconocido: television'`. En N1 de Natalia sale el WARN.

💥 **Simular fallo B: se caen los actuadores** (también demuestra la Parte 2: `wait_for_service` y los reintentos)

🟣 **NATALIA · N2:** matar solo el nodo de actuadores
```bash
pkill -f lib/domotica/actuadores
```
🟣 **NATALIA · N2:** intentar consultar (se queda en `waiting for service to become available...`; `Ctrl+C`)
```bash
ros2 service call /consultar_estado domotica_interfaces/srv/ConsultarEstado "{dispositivo: 'luz'}"
```
🟢 **LUCÍA · L2:** provocar un cambio que el controlador quiera ejecutar
```bash
ros2 param set /sensor_presencia_nodo presencia false
```
🟣 **NATALIA:** en N1, el controlador avisa `Servicio controlar_dispositivo no disponible. Se reintentara automaticamente.`
🎙 *Natalia: "Si se caen los actuadores, el controlador no se bloquea: avisa y lo vuelve a intentar."*

🟣 **NATALIA · N3:** levantar otra vez los actuadores
```bash
ros2 run domotica actuadores
```
🟣 **NATALIA:** en N1 sale `Servicio controlar_dispositivo recuperado.` y se aplican los cambios pendientes.

🟢 **LUCÍA · L2:** dejar la presencia como estaba
```bash
ros2 param set /sensor_presencia_nodo presencia true
```

> Al reiniciar, los actuadores arrancan con todo apagado. Si algún dispositivo no cuadra, se corrige solo en el siguiente cambio de los sensores.

🔧 Si `ros2 service call` se queda esperando cuando todo está encendido: `ros2 daemon stop; ros2 daemon start` y comprobar con `ros2 service list` que aparece `/consultar_estado`.

---

### Extra 3 · Panel web
**Qué es:** `web_bridge_nodo` abre una web en `localhost:8080`:
- **Muestra** los datos reales: lo que publica el agregador, el estado de cada dispositivo (con `consultar_estado`) y si hay conexión (con el watchdog).
- **Permite cambiar los sensores**, con sliders o botones de escenario. Lo hace cambiando los parámetros de los nodos de Lucía por la red, igual que un `ros2 param set`.
- **No decide nada:** las reglas siguen en el controlador.

▶️ **Funciona**

🟣 **NATALIA · navegador:**
```
http://localhost:8080
```
Pulsar **Intrusión** (se ve la alarma) y después **Llegada** (luz y calefacción).
🎙 *Natalia: "Extra 3, un panel web con los datos reales de ROS 2. Al pulsar un escenario cambio los sensores, que están en el ordenador de Lucía."*

🟢 **LUCÍA · L1:** enseñar que sus sensores publican los nuevos valores.
🎙 *Lucía: "Mis sensores reciben los nuevos valores por la red. Las reglas siguen en el controlador; la web no decide nada."*

💥 **Simular fallo: los sensores no están**

🟢 **LUCÍA · L1:** `Ctrl+C`

🟣 **NATALIA · navegador:** a los 12 s la web pasa a **desconectado**. Si se pulsa **Aplicar** o un escenario, sale un error del tipo `Sensor ambiente no disponible`.
🎙 *Natalia: "Si los sensores no están, la web lo indica y no puede cambiarlos."*

🔧 Si la web no carga: solo funciona en el ordenador de Natalia (`127.0.0.1`), y `web_bridge_nodo` tiene que aparecer en `ros2 node list`.

---

### Extra 4 · Desconexión del ordenador A (reflexión del enunciado)
Viene directamente del fallo anterior: los sensores de Lucía están apagados.

🟣 **NATALIA · N2:** el controlador mantiene el último estado de los dispositivos
```bash
ros2 service call /consultar_estado domotica_interfaces/srv/ConsultarEstado "{dispositivo: 'luz'}"
```
🎙 *Natalia: "Si se apaga el ordenador de los sensores, el controlador mantiene el último estado: aquí la luz sigue igual. Sin el watchdog nadie se enteraría; una casa real debería avisar al usuario y pasar a un modo seguro."*

## B6. Cierre
🎙 *"Sensores en un ordenador, inteligencia en otro, comunicación con ROS 2, y como extras vigilancia, consulta y web."*
