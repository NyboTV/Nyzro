# Nyzro Go (`cgo`) Wrapper

Idiomatic Go wrapper for Game Backends, Custom Launchers, and CDN Tools linking `nyzro_sdk`.

```go
m, err := nyzro.MountArchive("assets.nzo", "", 128)
defer m.Close()
data, err := m.ReadRange("levels/level01.bin", 0, 4096)
```
