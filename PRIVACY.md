# Privacy Policy / Datenschutzerklärung — Nyzro

*Last updated / Stand: 2026*  
*Applies to: Nyzro Studio (Desktop & Microsoft Store MSIX), Nyzro CLI (`nyzro`), Nyzro Free Unpacker (`nyzro-unpack`), and the Nyzro Developer SDK.*

---

## English — Privacy Policy

### 1. Controller (Responsible Entity)
**NYEO Digital** — Owner: Nico Eichhorn  
Umländerwiek links 61, 26871 Papenburg, Germany  
Email: `info@nyeo.eu` · Support: `support@nyeo.eu`  
Website: https://nyeo.eu · Repository: https://github.com/NyboTV/Nyzro

### 2. Core Principle: Local-First, Zero Telemetry, Zero Account
Nyzro is designed as a **100% local, offline-first archiving and compression application**.

* **No Personal Data Collection:** Nyzro does **not** collect, store, profile, sell, or transmit personal data, usage analytics, crash telemetry, or tracking identifiers to NYEO Digital or any third party.
* **No Accounts or Login:** Nyzro requires no user account, registration, or cloud sign-in.
* **Local File Access Only (`runFullTrust`):** On Windows (including the Microsoft Store MSIX package), Nyzro requests full-trust desktop access solely to read, compress, extract, verify, and convert local files and folders explicitly selected by the user, and to save local user preferences (such as UI language, theme, and compression profile) in the user's local `%APPDATA%` / AppData folder. Your files never leave your device.
* **No Ads:** Nyzro contains zero advertisements and zero third-party ad SDKs.

### 3. Network Access
* **Microsoft Store (MSIX) Version:** Updates are managed exclusively by the Microsoft Store. The built-in self-updater is automatically disabled, and Nyzro makes **zero outbound network requests** during normal operation.
* **Standalone / Installer Version (GitHub Releases):** Includes an optional, user-configurable update check (can be disabled anytime in *Settings*, disabled by default in Portable mode) that fetches a static public version manifest (`update.json`) from `nyzro.nyeo.eu` / GitHub Releases. Standard HTTP server access metadata (such as IP address and timestamp) is processed solely to deliver the manifest and download files and is not combined with any user profile.
* **Commercial SDK Offline Licensing:** Commercial `NYZLIC-1` license keys are verified 100% offline via Ed25519 signatures — zero license server calls and zero online DRM.

### 4. Local Diagnostic Logs (Opt-In Only)
Optional debug logging (`--debug` in CLI, or `NYZRO_SDK_DEBUG=1` / `nyzro_sdk_set_debug` in the SDK) is **disabled by default**. When explicitly enabled by a user or developer, logs are written strictly locally to disk and automatically redact user home paths (`<USER_HOME>`) and commercial license keys (`NYZLIC-[REDACTED]`). Logs are never uploaded automatically.

### 5. Contact & GDPR Rights (Art. 15–21 GDPR)
If you contact us voluntarily by email (`info@nyeo.eu` / `support@nyeo.eu`), we process your email address and message solely to handle your inquiry (Art. 6(1)(b)/(f) GDPR). Under the EU General Data Protection Regulation (GDPR), you have the right to access, rectify, erase, restrict processing, data portability, object, and lodge a complaint with a supervisory authority.

---

## Deutsch — Datenschutzerklärung (DSGVO)

### 1. Verantwortlicher
**NYEO Digital** — Inhaber: Nico Eichhorn  
Umländerwiek links 61, 26871 Papenburg, Deutschland  
E-Mail: `info@nyeo.eu` · Support: `support@nyeo.eu`  
Website: https://nyeo.eu · GitHub: https://github.com/NyboTV/Nyzro

### 2. Grundprinzip: 100 % lokal, keine Telemetrie, kein Konto
Nyzro ist eine **vollständig lokal arbeitende Archivierungs- und Komprimierungssoftware**.

* **Keine Erhebung personenbezogener Daten:** Nyzro erfasst, speichert, analysiert, verkauft oder überträgt **keinerlei personenbezogene Daten**, Nutzungsstatistiken, Telemetrie oder Tracking-IDs an NYEO Digital oder Dritte.
* **Kein Konto / kein Login:** Zur Nutzung von Nyzro ist weder ein Benutzerkonto noch eine Registrierung erforderlich.
* **Lokaler Dateizugriff (`runFullTrust`):** Unter Windows (einschließlich der Microsoft-Store-MSIX-App) benötigt Nyzro lokalen Dateisystemzugriff ausschließlich, um die vom Nutzer selbst ausgewählten Dateien und Ordner lokal zu packen, zu entpacken, zu prüfen und zu konvertieren sowie lokale Programmeinstellungen (z. B. Sprache, Farbschema, Kompressionsprofil) im lokalen Benutzerordner (`%APPDATA%` / AppData) zu speichern. Deine Dateien verlassen niemals dein Gerät.
* **Keine Werbung:** Nyzro enthält keinerlei Werbung und keine Werbe-SDKs Dritter.

### 3. Netzwerkverbindungen
* **Microsoft-Store-Version (MSIX):** Updates werden ausschließlich über den Microsoft Store ausgeliefert. Der integrierte Updater ist in der Store-Version automatisch deaktiviert; Nyzro baut im regulären Betrieb **keine ausgehenden Netzwerkverbindungen** auf.
* **Standalone- / Installer-Version (GitHub Releases):** Enthält eine optionale, jederzeit in den *Einstellungen* abschaltbare Update-Prüfung (im Portable-Modus standardmäßig deaktiviert), die ein statisches Versions-Manifest (`update.json`) über `nyzro.nyeo.eu` / GitHub Releases abruft. Dabei fallen technisch bedingt kurzzeitig normale HTTP-Verbindungsdaten (z. B. IP-Adresse, Zeitstempel) an, die ausschließlich der Auslieferung der Datei dienen und keinem Nutzerprofil zugeordnet werden.
* **Kommerzielle SDK-Lizenzierung:** Kommerzielle `NYZLIC-1`-Lizenzschlüssel werden zu 100 % offline per Ed25519-Signatur geprüft — kein Lizenzserver, kein Online-DRM.

### 4. Lokale Diagnose-Logs (nur auf ausdrückliche Aktivierung)
Optionale Debug-Protokolle (`--debug` in der CLI bzw. `NYZRO_SDK_DEBUG=1` / `nyzro_sdk_set_debug` im SDK) sind **standardmäßig deaktiviert**. Bei manueller Aktivierung werden Protokolle ausschließlich lokal gespeichert und schwärzen automatisch Benutzerpfade (`<USER_HOME>`) sowie Lizenzschlüssel (`NYZLIC-[REDACTED]`). Es erfolgt niemals ein automatischer Upload.

### 5. Kontakt & Betroffenenrechte (Art. 15–21 DSGVO)
Wenn du uns freiwillig per E-Mail (`info@nyeo.eu` / `support@nyeo.eu`) kontaktierst, verarbeiten wir deine Angaben ausschließlich zur Bearbeitung deiner Anfrage (Art. 6 Abs. 1 lit. b bzw. f DSGVO). Du hast nach der DSGVO jederzeit das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit, Widerspruch sowie das Beschwerderecht bei einer Datenschutzaufsichtsbehörde.
