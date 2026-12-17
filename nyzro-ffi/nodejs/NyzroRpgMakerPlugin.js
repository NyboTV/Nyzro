/*:
 * @target MZ
 * @plugindesc Nyzro Zero-Disk VFS & Serverless .nyzd Auto-Updater for RPG Maker MZ
 * @author NYEO Digital
 * @help Place nyzro_sdk.dll/.so/.dylib and @nyeo/nyzro-sdk beside the game (NW.js/Electron).
 */
(() => {
    if (typeof require !== 'function') return;
    const path = require('path');
    const fs = require('fs');

    window.NyzroRpgMaker = {
        _mount: null,
        init(archiveRelPath = 'data/game_assets.nzo', licenseKey = '', appId = '') {
            const cjsCandidates = [
                './nyzro_sdk.cjs',
                path.join(process.cwd(), 'js', 'plugins', 'nyzro_sdk.cjs'),
                '@nyeo/nyzro-sdk',
            ];
            let mod = null;
            for (const cand of cjsCandidates) {
                try {
                    mod = require(cand);
                    if (mod && mod.NyzroSDK) break;
                } catch (_) {
                    // try next candidate
                }
            }
            if (!mod || !mod.NyzroSDK) {
                throw new Error('Could not load CommonJS Nyzro SDK wrapper (nyzro_sdk.cjs / @nyeo/nyzro-sdk)');
            }
            this._sdk = new mod.NyzroSDK();
            if (appId) this._sdk.setAppId(appId);
            if (licenseKey) this._sdk.setLicenseKey(licenseKey);
            const full = path.join(process.cwd(), archiveRelPath);
            if (fs.existsSync(full)) {
                this._mount = this._sdk.mount(full, { cacheMb: 128 });
            }
            return !!this._mount;
        },
        readAssetBuffer(relPath) {
            if (!this._mount) throw new Error('Nyzro archive not mounted');
            return this._mount.read(relPath);
        },
        checkAndUpdate(manifestUrl, currentVersion, targetArchiveRel, publicKeyB64) {
            if (!this._sdk) return null;
            if (this._mount) { this._mount.close(); this._mount = null; }
            const target = path.join(process.cwd(), targetArchiveRel);
            const report = this._sdk.updaterApply({
                manifest_source: manifestUrl,
                current_version: currentVersion,
                target_archive: target,
                public_key_b64: publicKeyB64 || undefined,
            });
            this._mount = this._sdk.mount(target, { cacheMb: 128 });
            return report;
        }
    };
})();
