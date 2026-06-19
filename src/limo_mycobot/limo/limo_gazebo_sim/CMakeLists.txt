cmake_minimum_required(VERSION 3.8)
project(limo_gazebo_sim)

find_package(ament_cmake REQUIRED)

install(DIRECTORY
  config
  launch
  worlds
  DESTINATION share/${PROJECT_NAME}
)

install(PROGRAMS
  scripts/mimic_controller_updater.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
