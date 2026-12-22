<#
.SYNOPSIS
    Where the ZYDA engine spends its time. Builds zygote_profile and the engine in build\profile
    (Release code generation, /Ob2, plus debug information so that samples resolve to source lines)
    and runs it. Arguments are passed to zygote_profile, e.g. -- --performance 3 --optional
#>
param([Parameter(ValueFromRemainingArguments = $true)] [string[]] $ProfileArgs)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
$vs = & $vswhere -latest -prerelease -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
$cmakeDir = Join-Path $vs 'Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin'
$ninjaDir = Join-Path $vs 'Common7\IDE\CommonExtensions\Microsoft\CMake\Ninja'
if (-not $env:VCToolsInstallDir) {
    cmd /c "`"$(Join-Path $vs 'VC\Auxiliary\Build\vcvars64.bat')`" >nul 2>&1 && set" | ForEach-Object {
        if ($_ -match '^([^=]+)=(.*)$') { Set-Item -Path "env:$($matches[1])" -Value $matches[2] }
    }
}
$env:PATH = "$ninjaDir;$cmakeDir;$env:PATH"
$build = Join-Path $root 'build\profile'
& cmake -S $root -B $build -G Ninja -DCMAKE_BUILD_TYPE=Release -DZYGOTE_BUILD_PLUGIN=OFF `
    "-DCMAKE_CXX_FLAGS_RELEASE=/O2 /Ob2 /DNDEBUG /Zi" "-DCMAKE_EXE_LINKER_FLAGS_RELEASE=/DEBUG /OPT:REF /OPT:ICF" | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'CMake configure failed.' }
& cmake --build $build --parallel --target zygote_profile
if ($LASTEXITCODE -ne 0) { throw 'Build failed.' }
& (Join-Path $build 'Tools\zygote_profile.exe') @ProfileArgs
