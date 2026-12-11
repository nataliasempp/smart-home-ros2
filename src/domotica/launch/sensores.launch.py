from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():

    # Ejecutar exclusivamente los sensores de la vivienda.
    # El agregador, controlador y actuadores se ejecutan
    # en el segundo ordenador.

    return LaunchDescription([

        Node(
            package='domotica',
            executable='sensor_ambiente',
            name='sensor_ambiente_nodo',
            output='screen'
        ),

        Node(
            package='domotica',
            executable='sensor_presencia',
            name='sensor_presencia_nodo',
            output='screen'
        ),

        Node(
            package='domotica',
            executable='sensor_accesos',
            name='sensor_accesos_nodo',
            output='screen'
        )

    ])
