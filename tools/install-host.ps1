# Installs the mod into this PC's Windhawk 1.7.3 as a local mod, the way its "Compile Mod" button does
# (compiler flags and registry values taken from the UI extension's compilerUtils.ts / modConfigUtils.ts).
# Compiles as the current user, then asks for admin rights once to put the files and registry values in place.
#   .\tools\install-host.ps1 [-OldId mac-style-language-popup]   # OldId: take over that mod's settings and remove it
param([string]$Id = 'inline-language-switcher', [string]$OldId, [string]$Dll, [switch]$Elevated)
$ErrorActionPreference = 'Stop'
$src = (Resolve-Path "$PSScriptRoot\..\mods\$Id.wh.cpp").Path
$text = [IO.File]::ReadAllText($src)
function Meta($n) { [regex]::Match($text, "(?m)^// @$n\s+(.+?)\r?$").Groups[1].Value }
$version = Meta 'version'; $local = "local@$Id"
$log = "$env:TEMP\windhawk-install.log"

if (-not $Elevated) {
    $wh = 'C:\Program Files\Windhawk'; $c = "$wh\Compiler"
    $engine = "$wh\" + [regex]::Match((Get-Content -Raw "$wh\windhawk.ini"), 'EnginePath=(.+)').Groups[1].Value.Trim()
    $Dll = "$env:TEMP\${local}_${version}_$(Get-Random -Minimum 100000 -Maximum 999999).dll"
    $a = @('-std=c++23', '-O2', '-shared', '-DUNICODE', '-D_UNICODE', '-DWINVER=0x0A00', '-D_WIN32_WINNT=0x0A00', '-D_WIN32_IE=0x0A00',
        '-DNTDDI_VERSION=0x0A000008', '-D__USE_MINGW_ANSI_STDIO=0', '-DWH_MOD', "-DWH_MOD_ID=L`"$local`"", "-DWH_MOD_VERSION=L`"$version`"",
        "$engine\64\windhawk.lib", '-x', 'c++', $src, '-include', 'windhawk_api.h', '-target', 'x86_64-w64-mingw32',
        '-Wl,--export-all-symbols', '-o', $Dll) + ((Meta 'compilerOptions') -split '\s+')
    & "$c\bin\clang++.exe" @a
    if ($LASTEXITCODE) { throw "compile failed: $LASTEXITCODE" }
    Remove-Item $log -ErrorAction SilentlyContinue
    $args2 = "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Id $Id -Dll `"$Dll`" -Elevated" + $(if ($OldId) { " -OldId $OldId" })
    # Windows PowerShell, not pwsh: the Microsoft Store pwsh runs in a package container that can't create keys in HKLM
    Start-Process "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -Verb RunAs -Wait -WindowStyle Hidden -ArgumentList $args2
    Get-Content $log
    return
}

try {
    $data = "$env:ProgramData\Windhawk"; $mods = 'HKLM:\SOFTWARE\Windhawk\Engine\Mods'; $key = "$mods\$local"
    $name = Split-Path $Dll -Leaf
    Copy-Item $Dll "$data\Engine\Mods\64\$name"
    $old = "$mods\local@$OldId"
    if ($OldId -and (Test-Path $old) -and -not (Test-Path $key)) {
        $bak = "$PSScriptRoot\..\vm-share\host-backup"; New-Item -ItemType Directory -Force $bak | Out-Null
        reg export "HKLM\SOFTWARE\Windhawk\Engine\Mods\local@$OldId" "$bak\$OldId.reg" /y | Out-Null
        if ($LASTEXITCODE) { throw 'backup of the old settings failed' }
        Copy-Item "$data\ModsSource\local@$OldId.wh.cpp" $bak
        Set-ItemProperty $old Disabled 1 -Type DWord; Start-Sleep 3      # let the old one unload first
        Copy-Item $old $key -Recurse
        Remove-Item $old -Recurse
        Remove-Item "$data\ModsSource\local@$OldId.wh.cpp"
    }
    if (-not (Test-Path $key)) { New-Item $key -Force | Out-Null }
    if (-not (Test-Path "$key\Settings")) { New-Item "$key\Settings" | Out-Null }
    # settings the mod has gained since the installed version get their defaults, the user's own values stay
    $yaml = [regex]::Match($text, '(?s)// ==WindhawkModSettings==\s*/\*(.*?)\*/').Groups[1].Value
    foreach ($m in [regex]::Matches($yaml, '(?m)^- (\w+): (.*?)\r?$')) {
        $n = $m.Groups[1].Value; $v = $m.Groups[2].Value.Trim('"')
        if ($null -ne (Get-Item "$key\Settings").GetValue($n)) { continue }
        if ($v -in 'true', 'false') { $v = [int]($v -eq 'true') } elseif ($v -match '^-?\d+$') { $v = [int]$v }
        Set-ItemProperty "$key\Settings" $n $v -Type $(if ($v -is [int]) { 'DWord' } else { 'String' })
        "new setting: $n = $v" | Add-Content $log
    }
    Set-ItemProperty $key SettingsChangeTime ([int][DateTimeOffset]::Now.ToUnixTimeSeconds()) -Type DWord
    foreach ($kv in @{ Include = Meta 'include'; Exclude = ''; Architecture = Meta 'architecture'; Version = $version; LibraryFileName = $name }.GetEnumerator()) {
        Set-ItemProperty $key $kv.Key $kv.Value -Type String
    }
    Copy-Item $src "$data\ModsSource\$local.wh.cpp" -Force
    Set-ItemProperty $key Disabled 0 -Type DWord
    Start-Sleep 3
    foreach ($d in '32', '64') {      # leftovers; one still loaded somewhere just stays
        Get-ChildItem "$data\Engine\Mods\$d" | Where-Object { $_.Name -ne $name -and ($_.Name -like "${local}_*.dll" -or ($OldId -and $_.Name -like "local@${OldId}_*.dll")) } |
            Remove-Item -ErrorAction SilentlyContinue
    }
    "installed $local $version ($name)" | Add-Content $log
} catch {
    "FAILED: $_`n$($_.ScriptStackTrace)" | Add-Content $log
    if ($OldId -and (Test-Path "$old\Settings") -and -not (Test-Path "$key\Settings")) { Set-ItemProperty $old Disabled 0 -Type DWord; "the old mod is back on" | Add-Content $log }
}
