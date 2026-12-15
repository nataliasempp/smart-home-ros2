"""
Launch principal del sistema domótico.

Uso:
  ros2 launch domotica domotica.launch.py                          # todo
  ros2 launch domotica domotica.launch.py simular_sensores:=false  # hub

Argumento simular_sensores (true/false, por defecto true):
  true  -> lanza también los tres sensores simulados.
  false -> no los lanza; se usa en el hub de la ejecución distribuida
           (los sensores van en el ordenador A) y para reproducir rosbag.

Siempre lanza: agregador, actuadores, controlador (con los umbrales de
config/reglas.yaml) y los extras watchdog y web_bridge.
"""

from launch_ros.substitutions import FindPackageShare
from launch.substitutions import PathJoinSubstitution
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    simular = LaunchConfiguration('simular_sensores')
    acciones = [DeclareLaunchArgument('simular_sensores', default_value='true')]

    # Los sensores solo se ejecutan si la simulación está activada
    for sensor in (
        'sensor_ambiente',
        'sensor_presencia',
        'sensor_accesos'
    ):
        acciones.append(
            Node(
                package='domotica',
                executable=sensor,
                output='screen',
                condition=IfCondition(simular)
            )
        )

    # El agregador se ejecuta siempre
    acciones.append(
        Node(
            package='domotica',
            executable='agregador',
            output='screen'
        )
    )

    # Los actuadores se ejecutan siempre
    acciones.append(Node(
        package='domotica',
        executable='actuadores',
        name='actuadores_nodo',
        output='screen'
    ))

    acciones.append(Node(
        package='domotica',
        executable='controlador',
        name='controlador_nodo',
        output='screen',
        parameters=[PathJoinSubstitution([
            FindPackageShare('domotica'), 'config', 'reglas.yaml'])]
    ))

    # extra: Watchdog de sensores

    # Lanzamos el nodo encargado de supervisar la comunicación entre los sensores y el agregador.
    # si pasan 12 segundos sin recibir el estado de la casa, watchdog informa de la pérdida de comunicación.
    acciones.append(Node(
        package='domotica',
        executable='watchdog',
        name='watchdog_nodo',
        output='screen',
        parameters=[{'timeout': 12.0}]
    ))

    # extra: Interfaz web
    # la interfaz estara disponible en http://localhost:8080
    acciones.append(Node(
        package='domotica',
        executable='web_bridge',
        name='web_bridge_nodo',
        output='screen'
    ))

    # Devolvemos la lista completa de nodos que se deben ejecutar.
    return LaunchDescription(acciones)