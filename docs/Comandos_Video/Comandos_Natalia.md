# Comandos de Natalia

## N1: actualizar, compilar y consultar la IP

> Espera a que Lucía termine también la compilación; comparad el commit antes de seguir.

```bash
cd ~/Documentos/UC3M/Asignaturas/Sistemas/TrabajoFinal/smart-home-ros2
git pull
source /opt/ros/humble/setup.bash
colcon build --symlink-install
git log --oneline -1
hostname -I
```

## N1, N2 y N3: cargar el entorno en cada terminal

> Hazlo después de compilar y en cada terminal que vayas a usar.

```bash
cd ~/Documentos/UC3M/Asignaturas/Sistemas/TrabajoFinal/smart-home-ros2
source /opt/ros/humble/setup.bash && source install/setup.bash && source scripts/configurar_red.sh
```

## N1: comprobar conectividad

> Espera a que Lucía te pase la IP de su Wi-Fi. Si el ping falla, parad aquí y revisad la red antes de probar ROS 2.

```bash
read -r -p "IP de Lucia: " IP_LUCIA
ping -c 3 "$172.20.10.2."
sudo ufw status
```

## N1: probar multicast

> Ejecuta el receptor y avisa a Lucía. Espera a que ella envíe el mensaje y comprueba que aparece.
> Si el receptor sigue activo tras recibirlo, detenlo con Ctrl+C.

```bash
ros2 multicast receive
```

## N1: probar el listener

> Inicia el listener y avisa a Lucía para que ejecute el talker; espera a ver el mensaje recibido.
> Cuando lo hayas confirmado, detén listener y talker con Ctrl+C.

```bash
ros2 run demo_nodes_py listener
```

## N1: arrancar el sistema

> Arranca el hub y avisa a Lucía cuando esté listo para que inicie los sensores.

```bash
ros2 launch domotica domotica.launch.py simular_sensores:=false
```

## N2: grabar los escenarios

> Espera a que Lucía confirme que los valores iniciales están listos. Inicia la grabación del escenario 1 y avísale que puede empezar. Cuando confirme que terminó la secuencia, pulsa Ctrl+C.

```bash
mkdir -p bags
ros2 bag record -o bags/escenario1_llegada /ambiente_topic /presencia_topic /accesos_topic
```

> Para el escenario 2, espera a que Lucía confirme que restableció los valores iniciales. Inicia la grabación y avísale que puede empezar. Pulsa Ctrl+C cuando confirme que terminó.

```bash
ros2 bag record -o bags/escenario2_intrusion /ambiente_topic /presencia_topic /accesos_topic
```

> Ejecuta cuando hayas detenido ambas grabaciones.

```bash
ros2 bag info bags/escenario1_llegada && ros2 bag info bags/escenario2_intrusion
```

## N2: comprobar nodos, topics y parámetros

> Espera a que Lucía confirme que los sensores están arrancados.
> Deja `ros2 topic hz` activo unos segundos y detenlo con Ctrl+C antes de consultar el parámetro.

```bash
ros2 node list
ros2 topic hz /ambiente_topic
ros2 param get /controlador_nodo temp_min
```

## N3: mostrar el grafo

> Cierra `rqt_graph` con Ctrl+C antes de reproducir el rosbag.

```bash
ros2 run rqt_graph rqt_graph
```

## N2: probar el servicio de actuadores

> Ejecuta cuando el hub esté activo; coordina con Lucía para no interrumpir los cambios de sensores.

```bash
ros2 service call /controlar_dispositivo domotica_interfaces/srv/ControlDispositivo "{dispositivo: 'television', encender: true}"
```

## N1: reproducir el escenario grabado

> Pide a Lucía que detenga los sensores y espera su confirmación. Detén el hub con Ctrl+C y vuelve a arrancarlo.

```bash
ros2 launch domotica domotica.launch.py simular_sensores:=false
```

## N3: reproducir rosbag

> Cuando el hub vuelva a estar listo, reproduce el bag.

```bash
ros2 bag play bags/escenario1_llegada
```

## Navegador: abrir el panel web

```text
http://localhost:8080
```
