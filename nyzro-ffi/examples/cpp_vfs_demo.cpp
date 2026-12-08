// Nyzro Game VFS C++17 Starter Example
// Build on Windows (MSVC):
//   cl /std:c++17 /EHsc /I..\include /I..\cpp cpp_vfs_demo.cpp ..\lib\win-x64\nyzro_sdk.lib
#include "NyzroGameVfs.hpp"

#include <iostream>
#include <vector>

int main(int argc, char** argv) {
    try {
        std::cout << "Nyzro SDK v" << nyzro::NyzroLicense::sdk_version() << "\n";
        std::cout << "License: " << nyzro::NyzroLicense::status_json() << "\n";
        std::cout << "GPU: " << nyzro::NyzroBufferCodec::detect_gpu_json() << "\n";

        // 1. In-memory buffer compression round-trip with GameVfs profile
        const std::string sample = "Nyzro Zero-Disk VFS C++ Demo Payload";
        const auto compressed = nyzro::NyzroBufferCodec::compress(
            reinterpret_cast<const uint8_t*>(sample.data()),
            sample.size(),
            "demo.txt",
            nyzro::Profile::GameVfs,
            true
        );
        const auto restored = nyzro::NyzroBufferCodec::decompress(
            compressed.data(),
            compressed.size(),
            true
        );
        std::cout << "Buffer round-trip bytes: " << restored.size() << "\n";

        // 2. Optional archive mount + O(1) entry listing + range read
        if (argc >= 2) {
            auto mount = nyzro::NyzroArchiveMount::mount(argv[1], "", true, 64);
            std::cout << "Mounted entries: " << mount.entry_count() << "\n";
            std::cout << "Root dir JSON: " << mount.list_dir() << "\n";
            if (mount.entry_count() > 0) {
                const std::string first = mount.entry_path_at(0);
                const auto head = mount.read_range(first, 0, 64);
                std::cout << "First entry '" << first << "' read " << head.size() << " range bytes\n";
            }
        }
        return 0;
    } catch (const nyzro::NyzroException& ex) {
        std::cerr << "Nyzro error [" << ex.error_code() << "]: " << ex.what() << "\n";
        return 1;
    }
}
