cmake_minimum_required(VERSION 3.21)
project(nyzro_godot_vfs LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Point GODOT_CPP_DIR to your local godot-cpp checkout and NyzroSDK_DIR to Nyzro-SDK-vX.Y.Z/cmake
set(GODOT_CPP_DIR "${CMAKE_CURRENT_SOURCE_DIR}/godot-cpp" CACHE PATH "Path to godot-cpp")
if(DEFINED NYZRO_SDK_DIR AND NOT DEFINED NyzroSDK_DIR)
    set(NyzroSDK_DIR "${NYZRO_SDK_DIR}/cmake")
endif()

find_package(NyzroSDK REQUIRED)
add_subdirectory("${GODOT_CPP_DIR}" "${CMAKE_CURRENT_BINARY_DIR}/godot-cpp" EXCLUDE_FROM_ALL)

# Registers godot::NyzroVfsClient via nyzro_gdextension_init
add_library(nyzro_godot_vfs SHARED
    NyzroGodotExtension.hpp
    module_registration.cpp
)

target_include_directories(nyzro_godot_vfs PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}")
target_link_libraries(nyzro_godot_vfs PRIVATE godot::cpp Nyzro::SDK)
