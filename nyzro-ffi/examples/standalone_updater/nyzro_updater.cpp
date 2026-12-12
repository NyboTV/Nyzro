#include "NyzroGameVfs.hpp"
#include <iostream>
#include <string>

int main(int argc, char** argv) {
    if (argc < 4) {
        std::cout << "Usage: GameUpdater <manifest_url_or_path> <current_version> <target.nzo> [pubkey_b64]\n";
        return 2;
    }
    const std::string manifest = argv[1];
    const std::string cur_ver = argv[2];
    const std::string target = argv[3];
    const std::string pubkey = argc >= 5 ? argv[4] : "";

    std::string check_opts = std::string("{\"manifest_source\":\"") + manifest
        + "\",\"current_version\":\"" + cur_ver + "\"";
    if (!pubkey.empty()) {
        check_opts += ",\"public_key_b64\":\"" + pubkey + "\"";
    }
    check_opts += "}";

    try {
        const std::string plan = nyzro::NyzroAutoUpdater::check_json(check_opts);
        std::cout << "[Check] " << plan << "\n";

        std::string apply_opts = std::string("{\"manifest_source\":\"") + manifest
            + "\",\"current_version\":\"" + cur_ver
            + "\",\"target_archive\":\"" + target + "\"";
        if (!pubkey.empty()) {
            apply_opts += ",\"public_key_b64\":\"" + pubkey + "\"";
        }
        apply_opts += "}";

        const std::string report = nyzro::NyzroAutoUpdater::apply(
            apply_opts,
            nullptr,
            [](const char* ev_json) {
                std::cout << "[Progress] " << ev_json << "\n";
            }
        );
        std::cout << "[Done] " << report << "\n";
        return 0;
    } catch (const std::exception& ex) {
        std::cerr << "[Error] " << ex.what() << "\n";
        return 1;
    }
}
