from setuptools import find_packages, setup

package_name = 'domotica'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),

    data_files=[
        ('share/domotica/config', ['config/reglas.yaml']),
        ('share/domotica/launch', ['launch/domotica.launch.py','launch/sensores.launch.py']),
        ('share/ament_index/resource_index/packages',['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # extra: instalar archivos de la interfaz web
        ('share/domotica/web', [
            'web/index.html',
            'web/style.css',
            'web/app.js']),
    ],

    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='natalia',
    maintainer_email='nataliasemperess@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',

    extras_require={
        'test': [
            'pytest',
        ],
    },

    entry_points={
        'console_scripts': [
            'actuadores = domotica.actuadores:main',
            'controlador = domotica.controlador:main',
            'agregador = domotica.agregador:main',
            'sensor_accesos = domotica.sensor_accesos:main',
            'sensor_presencia = domotica.sensor_presencia:main',
            'sensor_ambiente = domotica.sensor_ambiente:main',
            # extra: supervision de la comunicacion
            'watchdog = domotica.watchdog:main',
            # extra: conexion de ROS 2 con la interfaz web
            'web_bridge = domotica.web_bridge:main',
        ],
    },
)