from launch_ros.substitutions import FindPackageShare
from launch.substitutions import PathJoinSubstitution
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():

    simular = LaunchConfiguration('simular_sensores')

    acciones = [
        DeclareLaunchArgument(
            'simular_sensores',
            default_value='true'
        )
    ]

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

    return LaunchDescription(acciones)
