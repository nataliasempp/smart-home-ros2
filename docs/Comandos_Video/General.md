# Guion de la demo: casa inteligente distribuida (Natalia + Lucía)

Reparto de máquinas (Parte 3 del enunciado):

| Ordenador | Persona | Qué ejecuta |
|---|---|---|
| **A: sensores** | **Lucía** (Ubuntu 22.04 en WSL 2) | `sensores.launch.py` → `sensor_ambiente_nodo`, `sensor_presencia_nodo`, `sensor_accesos_nodo` |
| **B: hub** | **Natalia** (Ubuntu 22.04 nativo) | `domotica.launch.py simular_sensores:=false` → `agregador_nodo`, `controlador_nodo`, `actuadores_nodo` + extras `watchdog_nodo` y `web_bridge_nodo` |

> **ROS 2 frente al enunciado (Noetic):** en ROS 2 no hay `roscore` ni `ROS_MASTER_URI`. Los nodos se descubren solos por DDS si comparten `ROS_DOMAIN_ID` (usamos **42**) y tienen `ROS_LOCALHOST_ONLY=0`. Esto sustituye al `export ROS_MASTER_URI / ROS_IP` del PDF. Conviene decirlo en el vídeo y en la memoria.
>
> Natalia es el hub porque tiene Linux nativo y el panel web solo escucha en `127.0.0.1:8080`, así que se abre en su navegador.

---

## 0. Preparación (antes de grabar, fuera de cámara)

### 0.1 Las dos: misma versión del código y compilación

**Natalia**
```bash
cd ~/Documentos/UC3M/Asignaturas/Sistemas/TrabajoFinal/smart-home-ros2
git pull
rm -rf build install log
source /opt/ros/humble/setup.bash
colcon build --symlink-install
git log --oneline -1          # anotar el commit
```

**Lucía**
```bash
cd ~/Proyecto_Domotica/smart-home-ros2
git checkout main && git pull
rm -rf build install log
source /opt/ros/humble/setup.bash
colcon build --symlink-install
git log --oneline -1          # tiene que ser EL MISMO commit que Natalia
```

> Si los `.msg`/`.srv` no son idénticos en las dos máquinas, los nodos se ven pero no se entienden. Por eso hay que tener el mismo commit.

### 0.2 Entorno en CADA terminal nueva (las dos)

Hay que ejecutarlo en todas las terminales que se abran, en las dos máquinas:

```bash
cd <ruta del repo>        # Natalia: ~/Documentos/UC3M/Asignaturas/Sistemas/TrabajoFinal/smart-home-ros2
                          # Lucía:   ~/Proyecto_Domotica/smart-home-ros2
source /opt/ros/humble/setup.bash
source install/setup.bash
source scripts/configurar_red.sh    # ROS_DOMAIN_ID=42, ROS_LOCALHOST_ONLY=0
```

### 0.3 Red

1. **Misma red las dos.** La WiFi de la uni (eduroam) suele bloquear el tráfico entre clientes. Lo más fiable es el **hotspot del móvil** de una de las dos.
2. **Lucía (solo una vez, WSL 2):** con la red NAT por defecto de WSL, el multicast DDS no sale de Windows. Hay que activar la red *mirrored* (requiere Windows 11 22H2 o superior):
   - En Windows, crear o editar `C:\Users\<usuario>\.wslconfig`:
     ```ini
     [wsl2]
     networkingMode=mirrored
     ```
   - En PowerShell **como administrador**:
     ```powershell
     wsl --shutdown
     Set-NetFirewallHyperVVMSetting -Name '{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}' -DefaultInboundAction Allow
     ```
   - Al reabrir Ubuntu, `hostname -I` debe dar la misma IP que Windows en el hotspot (172.20.10.x en el iPhone), no una IP interna de WSL.
   - Si Windows pregunta por el cortafuegos al lanzar ROS, permitir en **red privada**. Si hace falta, marcar el hotspot como red privada.
3. **IPs y ping:**

   **Natalia**
   ```bash
   hostname -I                  # → 172.20.10.9
   ping -c 3 172.20.10.2
   sudo ufw status              # si está "active":
   sudo ufw allow from 172.20.10.2
   ```
   **Lucía**
   ```bash
   hostname -I                  # → 172.20.10.2
   ping -c 3 172.20.10.9
   ```
4. **Prueba de multicast** (lo que usa el descubrimiento DDS):

   **Natalia:** `ros2 multicast receive`
   **Lucía:** `ros2 multicast send` → Natalia debe ver `Received from ...`. Después repetir al revés.
5. **Talker/listener** (lo recomienda el enunciado):

   **Natalia:** `ros2 run demo_nodes_py listener`
   **Lucía:** `ros2 run demo_nodes_py talker` → Natalia ve `I heard: Hello World...`

> Si el paso 4 o el 5 fallan con la red mirrored, ver el **Anexo: plan B (Discovery Server)** al final.

### 0.4 Grabar los dos escenarios rosbag (obligatorio, Parte 1 d)

Se graban **solo los 3 topics de sensores**. Natalia graba en el hub mientras Lucía mueve los sensores desde su máquina, así la grabación también es distribuida.

Los sensores publican a 1 / 0,5 / 0,2 Hz: sale un `EstadoCasa` cada ~5 s. Por eso hay `sleep 10` entre cambios.

**Lucía (T1):** sensores en marcha
```bash
ros2 launch domotica sensores.launch.py
```
**Natalia (T1):** hub en marcha, para ver que el escenario sale bien
```bash
ros2 launch domotica domotica.launch.py simular_sensores:=false
```

#### Escenario 1: llegada a casa fría y oscura, con ventana abierta

**Lucía (T2):** dejar los valores iniciales
```bash
ros2 param set /sensor_ambiente_nodo temperatura 17.0
ros2 param set /sensor_ambiente_nodo luminosidad 80.0
ros2 param set /sensor_presencia_nodo presencia true
ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno
```
**Natalia (T2):** empezar a grabar
```bash
mkdir -p bags
ros2 bag record -o bags/escenario1_llegada /ambiente_topic /presencia_topic /accesos_topic
```
**Lucía (T2):** guion del escenario (pegar el bloque entero)
```bash
sleep 10                                                              # luz ON + calefacción ON
ros2 param set /sensor_accesos_nodo accesos_abiertos ventana_salon; sleep 10   # WARN ahorro energético
ros2 param set /sensor_ambiente_nodo temperatura 25.0;              sleep 10   # calefacción OFF (> temp_max)
ros2 param set /sensor_ambiente_nodo luminosidad 300.0;             sleep 10   # luz OFF
ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno;       sleep 10
```
**Natalia (T2):** `Ctrl+C` para cerrar la grabación.

#### Escenario 2: casa vacía e intrusión por la puerta

**Lucía (T2):** valores iniciales
```bash
ros2 param set /sensor_ambiente_nodo temperatura 17.0
ros2 param set /sensor_ambiente_nodo luminosidad 80.0
ros2 param set /sensor_presencia_nodo presencia true
ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno
```
**Natalia (T2):**
```bash
ros2 bag record -o bags/escenario2_intrusion /ambiente_topic /presencia_topic /accesos_topic
```
**Lucía (T2):**
```bash
sleep 10                                                                  # luz ON + calefacción ON
ros2 param set /sensor_presencia_nodo presencia false;                  sleep 10   # luz OFF + calefacción OFF
ros2 param set /sensor_accesos_nodo accesos_abiertos puerta_principal;  sleep 10   # ALARMA ON
ros2 param set /sensor_presencia_nodo presencia true;                   sleep 10   # alarma OFF (vuelve alguien), luz/calef ON
ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno;           sleep 10
```
**Natalia (T2):** `Ctrl+C`, y después comprobar:
```bash
ros2 bag info bags/escenario1_llegada
ros2 bag info bags/escenario2_intrusion    # deben salir solo los 3 topics
```

> La carpeta `bags/` tiene que ir dentro del `.zip` de entrega.

### 0.5 Antes de darle a grabar el vídeo
- Las dos con el entorno cargado (0.2) en todas las terminales.
- Natalia: 4 terminales y el navegador listo. Lucía: 2 terminales.
- Cerrar todos los nodos de la preparación (`Ctrl+C`) para empezar de cero.

---

## 1. Vídeo (máx. 5 min): primero lo básico, luego los extras

Tiempos orientativos. Las esperas de ~10 s se pueden acelerar al editar.

### Bloque 1: arranque distribuido (0:00 – 0:40)

**Natalia (T1):** hub
```bash
ros2 launch domotica domotica.launch.py simular_sensores:=false
```
→ Se ve `Agregador iniciado. Esperando sensores.`, `Controlador iniciado...`, `Actuadores iniciados...`, `Watchdog iniciado...` y `Servidor web disponible en http://localhost:8080`.

**Lucía (T1):** sensores
```bash
ros2 launch domotica sensores.launch.py
```
→ Sensores a 1 Hz, 0,5 Hz y 0,2 Hz. En la terminal de Natalia empiezan a salir `Estado publicado: 17.0 C | 80.0 lux | Presencia: True | Accesos: []`, luego `luz: ON` y `calefaccion: ON`, y `SERVICIO OK: ...`.

Qué decir: "Lucía es el ordenador A con los sensores y Natalia el hub B. Se descubren por DDS con el mismo `ROS_DOMAIN_ID`, sin roscore."

### Bloque 2: comprobar la comunicación entre máquinas (0:40 – 1:20)

**Lucía (T2):** ve los nodos de Natalia y el topic que publica su agregador
```bash
ros2 node list                                  # 8 nodos: los 3 suyos + 5 del hub
ros2 topic echo /estado_casa_topic --once       # lo publica el agregador de Natalia
```
**Natalia (T2):** ve los sensores de Lucía y sus frecuencias distintas
```bash
ros2 node list
ros2 topic list
ros2 topic hz /ambiente_topic                   # ~1 Hz   (Ctrl+C)
ros2 topic hz /accesos_topic                    # ~0.2 Hz (Ctrl+C)
ros2 param get /controlador_nodo temp_min       # 19.0, sale de config/reglas.yaml
```
**Natalia (T3):** grafo
```bash
ros2 run rqt_graph rqt_graph
```
(Quitar los filtros *Dead sinks* y *Leaf topics*. Si falta algún nodo: `ros2 daemon stop && ros2 daemon start` y *Refresh*.) Hacer captura para la memoria (`docs/capturas/05_grafo_distribuido.png`).

### Bloque 3: reglas + servicio en vivo (1:20 – 2:30)

Lucía cambia sus sensores y se ve la reacción en el hub de Natalia (T1). Esperar unos 10 s entre comandos.

**Lucía (T2):**
```bash
ros2 param set /sensor_accesos_nodo accesos_abiertos ventana_salon     # Natalia: WARN "Ahorro energetico..."
ros2 param set /sensor_ambiente_nodo temperatura 21.0                  # nada cambia (histéresis 19–24)
ros2 param set /sensor_ambiente_nodo temperatura 25.0                  # calefaccion: OFF
ros2 param set /sensor_presencia_nodo presencia false                  # luz: OFF + ALARMA ON (casa vacía + ventana abierta)
ros2 param set /sensor_accesos_nodo accesos_abiertos ninguno           # alarma: OFF
ros2 param set /sensor_presencia_nodo presencia true                   # luz: ON otra vez
```
Qué decir: "el controlador solo llama al servicio `controlar_dispositivo` cuando cambia el estado de un dispositivo, no en cada mensaje".

**Natalia (T2):** el servicio a mano, con un dispositivo que no existe
```bash
ros2 service call /controlar_dispositivo domotica_interfaces/srv/ControlDispositivo "{dispositivo: 'television', encender: true}"
# → exito=False, 'Dispositivo desconocido: television'
```

### Bloque 4: reproducir rosbag sin sensores (2:30 – 3:20)

**Lucía (T1):** `Ctrl+C` en los sensores.

**Natalia (T1):** `Ctrl+C` y relanzar el hub para empezar con todo apagado
```bash
ros2 launch domotica domotica.launch.py simular_sensores:=false
```
**Natalia (T2):**
```bash
ros2 node list                                  # no hay ningún sensor_*
ros2 bag play bags/escenario1_llegada
```
→ En T1 se repite el escenario 1: luz/calef ON, WARN, calef OFF, luz OFF.
Si hay tiempo, `ros2 bag play bags/escenario2_intrusion` (o decir que el segundo está en la entrega).

### Bloque 5: EXTRAS (3:20 – 4:40)

**Extra 1: watchdog (recuperación).** Ahora mismo no hay sensores, así que a los 12 s el watchdog avisa en T1 de Natalia: `Sensores desconectados: No se recibe EstadoCasa`.

**Lucía (T1):**
```bash
ros2 launch domotica sensores.launch.py
```
→ En T1 de Natalia: `Comunicacion con los sensores establecida`.

**Extra 2: segundo servicio `consultar_estado`.** Lo llama Lucía desde su máquina contra los actuadores de Natalia:

**Lucía (T2):**
```bash
ros2 service call /consultar_estado domotica_interfaces/srv/ConsultarEstado "{dispositivo: 'luz'}"
ros2 service call /consultar_estado domotica_interfaces/srv/ConsultarEstado "{dispositivo: 'calefaccion'}"
ros2 service call /consultar_estado domotica_interfaces/srv/ConsultarEstado "{dispositivo: 'television'}"   # exito=False
```

**Extra 3: panel web.** **Natalia:** abrir en el navegador `http://localhost:8080`.
- Se ven los datos reales (temperatura, lux, presencia, accesos), el estado de la conexión del watchdog y los dispositivos.
- Usar los botones de **Escenarios inteligentes**: *intrusión* (alarma) y luego *llegada*, o mover los sliders y pulsar **Aplicar**.
- Qué decir: "la web cambia los parámetros de los sensores, que están **en el ordenador de Lucía**, por la red. Las reglas siguen en el controlador, la web no decide nada". Se ve en la terminal de Lucía cómo cambian sus valores publicados.

**Extra 4: desconexión del ordenador A (reflexión del enunciado).**

**Lucía (T1):** `Ctrl+C` (o apagar la WiFi).

→ Natalia: el agregador deja de publicar, el controlador **mantiene el último estado** (no apaga nada por su cuenta) y a los 12 s el watchdog avisa. El panel web pasa a "desconectado".

Qué decir: "sin watchdog, una casa real se quedaría con la última decisión sin avisar a nadie. Lo correcto es notificar al usuario y pasar a un modo seguro".

### Cierre (4:40 – 5:00)
Resumen: 3 mensajes propios + 2 servicios, 5+1 nodos obligatorios + 2 de extras, launch con `simular_sensores`, dos rosbag y ejecución en dos ordenadores.

---

## Chuleta rápida

| Momento | Natalia (hub B) | Lucía (sensores A) |
|---|---|---|
| Arranque | `ros2 launch domotica domotica.launch.py simular_sensores:=false` | `ros2 launch domotica sensores.launch.py` |
| Comprobar | `ros2 node list`, `ros2 topic hz /ambiente_topic`, `rqt_graph` | `ros2 node list`, `ros2 topic echo /estado_casa_topic --once` |
| Reglas | mira T1 | `ros2 param set /sensor_... ...` |
| Rosbag | relanzar hub + `ros2 bag play bags/escenarioX` | `Ctrl+C` sensores |
| Extras | navegador `localhost:8080` | relanzar sensores, `ros2 service call /consultar_estado ...`, `Ctrl+C` final |

## Problemas típicos

| Síntoma | Solución |
|---|---|
| `ros2 node list` no muestra los nodos de la otra | Mismo `ROS_DOMAIN_ID`? (`echo $ROS_DOMAIN_ID`). `ros2 daemon stop && ros2 daemon start`. Repetir 0.3. |
| Se ven los nodos pero `topic echo` no recibe nada | Commits distintos (recompilar las dos) o cortafuegos (ufw / Windows). |
| `Node not found` al hacer `param set` | Los sensores de Lucía no están lanzados. |
| El controlador avisa `Servicio controlar_dispositivo no disponible` | Los actuadores no están en marcha; reintenta solo. |
| La web no carga | Solo funciona en la máquina de Natalia (`127.0.0.1`). Comprobar que `web_bridge_nodo` está vivo. |
| Al reproducir el bag salen datos mezclados | Los sensores de Lucía siguen vivos: `Ctrl+C`. |

---

## Anexo: plan B si el descubrimiento multicast no funciona (Discovery Server de Fast DDS)

Natalia hace de servidor de descubrimiento y todos los nodos se conectan a su IP por unicast.

**Natalia (terminal extra, se deja abierta):**
```bash
fastdds discovery --server-id 0 --ip-address 172.20.10.9 --port 11811
```
**Las dos, en cada terminal** (además de 0.2):
```bash
export ROS_DISCOVERY_SERVER=172.20.10.9:11811
```
Para que funcionen `ros2 node list`, `topic echo` o `rqt_graph`, crear `scripts/super_client.xml` (las dos, cambiando la IP):
```xml
<?xml version="1.0" encoding="UTF-8" ?>
<dds>
  <profiles xmlns="http://www.eprosima.com/XMLSchemas/fastRTPS_Profiles">
    <participant profile_name="super_client_profile" is_default_profile="true">
      <rtps>
        <builtin>
          <discovery_config>
            <discoveryProtocol>SUPER_CLIENT</discoveryProtocol>
            <discoveryServersList>
              <RemoteServer prefix="44.53.00.5f.45.50.52.4f.53.49.4d.41">
                <metatrafficUnicastLocatorList>
                  <locator><udpv4><address>172.20.10.9</address><port>11811</port></udpv4></locator>
                </metatrafficUnicastLocatorList>
              </RemoteServer>
            </discoveryServersList>
          </discovery_config>
        </builtin>
      </rtps>
    </participant>
  </profiles>
</dds>
```
y en las terminales de herramientas (no hace falta en las de los launch):
```bash
export FASTRTPS_DEFAULT_PROFILES_FILE=$PWD/scripts/super_client.xml
ros2 daemon stop && ros2 daemon start
```
Si se usa, explicarlo en la memoria como alternativa al multicast bloqueado por la red o por WSL.
