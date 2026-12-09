param([ValidateSet('photocraft','vectorcraft','designcraft')][string[]]$Apps=@('photocraft','vectorcraft','designcraft'))
$ErrorActionPreference='Stop'
$repoRoot=Split-Path -Parent $PSScriptRoot
$manifest=Get-Content -LiteralPath (Join-Path $repoRoot 'manifest.json') -Raw | ConvertFrom-Json
foreach($toolName in @('python','cargo')) { if(-not(Get-Command $toolName -ErrorAction SilentlyContinue)) { throw "Missing $toolName; see README build prerequisites." } }
& python -B (Join-Path $PSScriptRoot 'validate.py')
if($LASTEXITCODE -ne 0){throw 'Catalog validation failed'}
& python -B (Join-Path $PSScriptRoot 'fetch_sources.py') @Apps
if($LASTEXITCODE -ne 0){throw 'Source download or checksum verification failed'}
& python -B (Join-Path $PSScriptRoot 'apply_sources.py') @Apps
if($LASTEXITCODE -ne 0){throw 'Catalog application failed'}
$env:CARGO_TARGET_DIR=Join-Path $repoRoot '_work/target'
$env:CARGO_PROFILE_RELEASE_LTO='false'
$env:CARGO_PROFILE_RELEASE_CODEGEN_UNITS='16'
$env:CARGO_PROFILE_RELEASE_DEBUG='0'
$env:CXXFLAGS='/utf-8'
$env:CFLAGS='/utf-8'
$cargoHome=if($env:CARGO_HOME){$env:CARGO_HOME}else{Join-Path $env:USERPROFILE '.cargo'}
$rustFlags=@('-C','target-feature=+crt-static',("--remap-path-prefix=$repoRoot=/build/artcraft-zh-cn"),("--remap-path-prefix=$cargoHome=/build/cargo"))
$env:CARGO_ENCODED_RUSTFLAGS=$rustFlags -join [char]31
$env:CRAFT_I18N_DIR=Join-Path $repoRoot ('_work/sources/'+$manifest.i18n.folder)
$env:CRAFT_I18N_REQUIRED='1'
foreach($appName in $Apps) {
    $spec=$manifest.apps.$appName
    $sourceRoot=Join-Path $repoRoot ('_work/sources/'+$spec.source.folder)
    $env:CRAFT_FONTS_DIR=Join-Path $repoRoot ('_work/sources/'+$spec.fonts.folder)
    Push-Location -LiteralPath $sourceRoot
    try {
        & cargo +1.95.0 build --locked --release --target x86_64-pc-windows-msvc -p $appName
        if($LASTEXITCODE -ne 0){throw "$appName build failed"}
        $outputRoot=Join-Path $repoRoot ('dist/'+$appName)
        New-Item -ItemType Directory -Path $outputRoot -Force | Out-Null
        Copy-Item -LiteralPath (Join-Path $env:CARGO_TARGET_DIR ('x86_64-pc-windows-msvc/release/'+$appName+'.exe')) -Destination $outputRoot -Force
    } finally { Pop-Location }
}
