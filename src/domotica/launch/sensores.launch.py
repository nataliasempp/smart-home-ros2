"""
Launch del ordenador A (sensores) en la ejecución distribuida.

Uso:
  ros2 launch domotica sensores.launch.py

Lanza solo los tres sensores simulados. El resto del sistema se lanza
en el hub (ordenador B) con:
  ros2 launch domotica domotica.launch.py simular_sensores:=false
Ambos equipos deben compartir ROS_DOMAIN_ID (scripts/configurar_red.sh).
"""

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
