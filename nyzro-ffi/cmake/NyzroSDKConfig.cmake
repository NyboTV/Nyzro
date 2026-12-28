# Nyzro Developer & Game Engine SDK — CMake Package Configuration (v0.3.0)
# Copyright (c) 2026 Nyeo. All Rights Reserved.
# Usage:
#   list(APPEND CMAKE_PREFIX_PATH "${CMAKE_CURRENT_SOURCE_DIR}/third_party/nyzro-sdk/cmake")
#   find_package(NyzroSDK REQUIRED)
#   target_link_libraries(my_game PRIVATE Nyzro::SDK)

if(TARGET Nyzro::SDK)
    return()
endif()

get_filename_component(_NYZRO_CMAKE_DIR "${CMAKE_CURRENT_LIST_FILE}" DIRECTORY)
get_filename_component(NyzroSDK_ROOT_DIR "${_NYZRO_CMAKE_DIR}/.." ABSOLUTE)

set(NyzroSDK_VERSION "0.3.0")
set(NyzroSDK_INCLUDE_DIRS
    "${NyzroSDK_ROOT_DIR}/include"
    "${NyzroSDK_ROOT_DIR}/cpp"
)
if(EXISTS "${NyzroSDK_ROOT_DIR}/nyzro_sdk.h")
    list(APPEND NyzroSDK_INCLUDE_DIRS "${NyzroSDK_ROOT_DIR}")
endif()

if(WIN32)
    set(_NYZRO_DLL "${NyzroSDK_ROOT_DIR}/bin/win-x64/nyzro_sdk.dll")
    set(_NYZRO_LIB "${NyzroSDK_ROOT_DIR}/lib/win-x64/nyzro_sdk.lib")
    if(NOT EXISTS "${_NYZRO_DLL}" AND EXISTS "${NyzroSDK_ROOT_DIR}/nyzro_sdk.dll")
        set(_NYZRO_DLL "${NyzroSDK_ROOT_DIR}/nyzro_sdk.dll")
    endif()
    if(NOT EXISTS "${_NYZRO_LIB}" AND EXISTS "${NyzroSDK_ROOT_DIR}/nyzro_sdk.lib")
        set(_NYZRO_LIB "${NyzroSDK_ROOT_DIR}/nyzro_sdk.lib")
    endif()
    if(NOT EXISTS "${_NYZRO_LIB}" AND EXISTS "${NyzroSDK_ROOT_DIR}/nyzro_sdk.dll.lib")
        set(_NYZRO_LIB "${NyzroSDK_ROOT_DIR}/nyzro_sdk.dll.lib")
    endif()
    if(NOT EXISTS "${_NYZRO_DLL}")
        set(_NYZRO_DLL "${NyzroSDK_ROOT_DIR}/../target/release/nyzro_sdk.dll")
    endif()
    if(NOT EXISTS "${_NYZRO_LIB}")
        if(EXISTS "${NyzroSDK_ROOT_DIR}/../target/release/nyzro_sdk.lib")
            set(_NYZRO_LIB "${NyzroSDK_ROOT_DIR}/../target/release/nyzro_sdk.lib")
        else()
            set(_NYZRO_LIB "${NyzroSDK_ROOT_DIR}/../target/release/nyzro_sdk.dll.lib")
        endif()
    endif()

    add_library(Nyzro::SDK SHARED IMPORTED)
    set_target_properties(Nyzro::SDK PROPERTIES
        IMPORTED_LOCATION "${_NYZRO_DLL}"
        IMPORTED_IMPLIB "${_NYZRO_LIB}"
        INTERFACE_INCLUDE_DIRECTORIES "${NyzroSDK_INCLUDE_DIRS}"
        INTERFACE_COMPILE_FEATURES cxx_std_17
    )
elseif(ANDROID)
    if(ANDROID_ABI STREQUAL "armeabi-v7a")
        set(_NYZRO_ANDROID_SO "${NyzroSDK_ROOT_DIR}/bin/android-armv7/libnyzro_sdk.so")
    else()
        set(_NYZRO_ANDROID_SO "${NyzroSDK_ROOT_DIR}/bin/android-arm64/libnyzro_sdk.so")
    endif()
    add_library(Nyzro::SDK SHARED IMPORTED)
    set_target_properties(Nyzro::SDK PROPERTIES
        IMPORTED_LOCATION "${_NYZRO_ANDROID_SO}"
        INTERFACE_INCLUDE_DIRECTORIES "${NyzroSDK_INCLUDE_DIRS}"
        INTERFACE_COMPILE_FEATURES cxx_std_17
    )
elseif(IOS)
    if(CMAKE_OSX_SYSROOT MATCHES "iphonesimulator")
        set(_NYZRO_IOS_A "${NyzroSDK_ROOT_DIR}/lib/ios-sim-arm64/libnyzro_sdk.a")
    else()
        set(_NYZRO_IOS_A "${NyzroSDK_ROOT_DIR}/lib/ios-arm64/libnyzro_sdk.a")
    endif()
    add_library(Nyzro::SDK STATIC IMPORTED)
    set_target_properties(Nyzro::SDK PROPERTIES
        IMPORTED_LOCATION "${_NYZRO_IOS_A}"
        INTERFACE_INCLUDE_DIRECTORIES "${NyzroSDK_INCLUDE_DIRS}"
        INTERFACE_LINK_LIBRARIES "-framework Security;-framework Foundation"
        INTERFACE_COMPILE_FEATURES cxx_std_17
    )
elseif(APPLE)
    if(CMAKE_OSX_ARCHITECTURES MATCHES "x86_64" OR CMAKE_SYSTEM_PROCESSOR MATCHES "x86_64|AMD64")
        set(_NYZRO_DYLIB "${NyzroSDK_ROOT_DIR}/bin/macos-x64/libnyzro_sdk.dylib")
    else()
        set(_NYZRO_DYLIB "${NyzroSDK_ROOT_DIR}/bin/macos-arm64/libnyzro_sdk.dylib")
    endif()
    if(NOT EXISTS "${_NYZRO_DYLIB}")
        set(_NYZRO_DYLIB "${NyzroSDK_ROOT_DIR}/bin/macos-arm64/libnyzro_sdk.dylib")
    endif()
    if(NOT EXISTS "${_NYZRO_DYLIB}")
        set(_NYZRO_DYLIB "${NyzroSDK_ROOT_DIR}/target/release/libnyzro_sdk.dylib")
    endif()
    if(NOT EXISTS "${_NYZRO_DYLIB}")
        set(_NYZRO_DYLIB "${NyzroSDK_ROOT_DIR}/../target/release/libnyzro_sdk.dylib")
    endif()
    add_library(Nyzro::SDK SHARED IMPORTED)
    set_target_properties(Nyzro::SDK PROPERTIES
        IMPORTED_LOCATION "${_NYZRO_DYLIB}"
        INTERFACE_INCLUDE_DIRECTORIES "${NyzroSDK_INCLUDE_DIRS}"
        INTERFACE_COMPILE_FEATURES cxx_std_17
    )
else()
    if(CMAKE_SYSTEM_PROCESSOR MATCHES "aarch64|arm64|ARM64")
        set(_NYZRO_SO "${NyzroSDK_ROOT_DIR}/bin/linux-arm64/libnyzro_sdk.so")
    else()
        set(_NYZRO_SO "${NyzroSDK_ROOT_DIR}/bin/linux-x64/libnyzro_sdk.so")
    endif()
    if(NOT EXISTS "${_NYZRO_SO}")
        set(_NYZRO_SO "${NyzroSDK_ROOT_DIR}/bin/linux-x64/libnyzro_sdk.so")
    endif()
    if(NOT EXISTS "${_NYZRO_SO}")
        set(_NYZRO_SO "${NyzroSDK_ROOT_DIR}/target/release/libnyzro_sdk.so")
    endif()
    if(NOT EXISTS "${_NYZRO_SO}")
        set(_NYZRO_SO "${NyzroSDK_ROOT_DIR}/../target/release/libnyzro_sdk.so")
    endif()
    add_library(Nyzro::SDK SHARED IMPORTED)
    set_target_properties(Nyzro::SDK PROPERTIES
        IMPORTED_LOCATION "${_NYZRO_SO}"
        INTERFACE_INCLUDE_DIRECTORIES "${NyzroSDK_INCLUDE_DIRS}"
        INTERFACE_COMPILE_FEATURES cxx_std_17
    )
endif()

set(NyzroSDK_FOUND TRUE)
