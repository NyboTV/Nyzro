# Nyzro Go (`cgo`) Wrapper

Idiomatic Go wrapper for Game Backends, Custom Launchers, and CDN Tools linking `nyzro_sdk`.

## Install

```bash
go get github.com/NyboTV/Nyzro/nyzro-ffi/go@latest
```

## Quickstart

```go
import nyzro "github.com/NyboTV/Nyzro/nyzro-ffi/go"

m, err := nyzro.MountArchive("assets.nzo", "", 128)
defer m.Close()
data, err := m.ReadRange("levels/level01.bin", 0, 4096)
```

Commercial offline licenses (`NYZLIC-2`): https://nyeo.eu/nyzro
