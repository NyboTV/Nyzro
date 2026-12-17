param(
    [Parameter(Mandatory=$true)][string]$GodotCppDir,
    [string]$Platform = "windows",
    [string]$Arch = "x86_64",
    [string]$BuildDir = "build-gdext"
)
$ErrorActionPreference = "Stop"
cmake -S "$PSScriptRoot" -B "$BuildDir" -DCMAKE_BUILD_TYPE=Release -DGODOT_CPP_DIR="$GodotCppDir" -DNyzroSDK_DIR="$PSScriptRoot\..\cmake"
cmake --build "$BuildDir" --config Release --parallel
Write-Host "Built Nyzro Godot 4 GDExtension into $BuildDir"
