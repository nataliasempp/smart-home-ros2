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

    # Los sensores solo se ejecutan si la simulacion esta activada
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

    # Lanzamos el nodo encargado de supervisar la comunicacion entre los sensores y el agregador.
    # si pasan 12 segundos sin recibir el estado de la casa, watchdog informa de la perdida de comunicacion.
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