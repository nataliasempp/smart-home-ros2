cmake_minimum_required(VERSION 3.8)
project(domotica_interfaces)

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/Ambiente.msg"
  "msg/Accesos.msg"
  "msg/EstadoCasa.msg"
  "srv/ControlDispositivo.srv"
  "srv/ConsultarEstado.srv"
)

ament_export_dependencies(rosidl_default_runtime)

ament_package()
