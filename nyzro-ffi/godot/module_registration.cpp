/*
 * Nyzro Godot 4 GDExtension Module Registration
 * Copyright (c) 2026 Nyeo. All Rights Reserved.
 * Contact & Commercial Licensing: info@nyeo.eu
 */

#include "NyzroGodotExtension.hpp"

#include <gdextension_interface.h>
#include <godot_cpp/core/defs.hpp>
#include <godot_cpp/godot.hpp>

using namespace godot;

void initialize_nyzro_module(ModuleInitializationLevel p_level) {
    if (p_level != MODULE_INITIALIZATION_LEVEL_SCENE) {
        return;
    }
    ClassDB::register_class<NyzroVfsClient>();
}

void uninitialize_nyzro_module(ModuleInitializationLevel p_level) {
    if (p_level != MODULE_INITIALIZATION_LEVEL_SCENE) {
        return;
    }
    nyzro::NyzroLicense::shutdown_all();
}

extern "C" {
GDExtensionBool GDE_EXPORT nyzro_gdextension_init(
    GDExtensionInterfaceGetProcAddress p_get_proc_address,
    const GDExtensionClassLibraryPtr p_library,
    GDExtensionInitialization *r_initialization
) {
    godot::GDExtensionBinding::InitObject init_obj(p_get_proc_address, p_library, r_initialization);

    init_obj.register_initializer(initialize_nyzro_module);
    init_obj.register_terminator(uninitialize_nyzro_module);
    init_obj.set_minimum_library_initialization_level(MODULE_INITIALIZATION_LEVEL_SCENE);

    return init_obj.init();
}
}
