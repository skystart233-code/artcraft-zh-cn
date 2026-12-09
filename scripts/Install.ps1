[CmdletBinding()]
param([string]$InstallDir,[switch]$Restore,[switch]$Check)
$ErrorActionPreference='Stop'
$packageRoot=$PSScriptRoot
$patch=Get-Content -LiteralPath (Join-Path $packageRoot 'patch.json') -Raw | ConvertFrom-Json
$appName=[string]$patch.app
if($appName -notin @('photocraft','vectorcraft','designcraft')) { throw 'Unknown patch application' }
$displayNames=@{photocraft='PhotoCraft';vectorcraft='VectorCraft';designcraft='DesignCraft'}
$displayName=$displayNames[$appName]
if(-not $InstallDir) {
    $candidates=@(
        (Join-Path $env:ProgramFiles $displayName),
        (Join-Path $env:ProgramFiles ('ArtCraft/'+$displayName)),
        (Join-Path $env:LOCALAPPDATA ('Programs/ArtCraft/'+$displayName)),
        (Join-Path $env:LOCALAPPDATA ('Programs/'+$displayName))
    ) | Select-Object -Unique
    $installedCandidates=@($candidates | Where-Object { Test-Path -LiteralPath (Join-Path $_ ($appName+'.exe')) })
    if($installedCandidates.Count -ne 1) { throw 'Specify the installation folder with -InstallDir. No unique installed application was found.' }
    $InstallDir=$installedCandidates[0]
}
$InstallDir=[IO.Path]::GetFullPath($InstallDir)
$target=Join-Path $InstallDir ($appName+'.exe')
if(-not(Test-Path -LiteralPath $target)){throw 'Installed GUI executable not found'}
if((Get-Item -LiteralPath $target).VersionInfo.ProductVersion -ne $patch.version){throw "This patch requires $displayName $($patch.version). Do not apply it to another version."}
$running=@(Get-Process -Name $appName -ErrorAction SilentlyContinue)
if($running.Count){throw "Save documents and close $displayName before continuing."}
$backupRoot=Join-Path $InstallDir ('zh-cn-backups/'+$patch.version)
$backup=Join-Path $backupRoot ($appName+'.exe')
$statePath=Join-Path $backupRoot 'state.json'
function FileHash([string]$Path){return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLower()}
if($Restore){
    if(-not(Test-Path -LiteralPath $backup) -or -not(Test-Path -LiteralPath $statePath)){throw 'Original program backup not found'}
    $state=Get-Content -LiteralPath $statePath -Raw | ConvertFrom-Json
    if((FileHash $backup) -ne $state.originalSha256){throw 'Original backup checksum mismatch'}
    if((FileHash $target) -notin @($state.patchedSha256,$state.originalSha256)){throw 'The installed executable changed after this patch. Refusing to overwrite it.'}
    $source=$backup
} else {
    $source=Join-Path $packageRoot ('payload/'+$appName+'.exe')
    if((FileHash $source) -ne $patch.sha256){throw 'Patch executable checksum mismatch'}
    if(Test-Path -LiteralPath $statePath){
        $state=Get-Content -LiteralPath $statePath -Raw | ConvertFrom-Json
        if((FileHash $backup) -ne $state.originalSha256){throw 'Original backup checksum mismatch'}
        if((FileHash $target) -notin @($state.patchedSha256,$state.originalSha256,$patch.sha256)){throw 'The installed executable changed after the previous patch.'}
    } elseif(Test-Path -LiteralPath $backup){throw 'A backup exists without its checksum record; inspect it before continuing.'}
}
if($Check){[pscustomobject]@{Application=$displayName;Version=$patch.version;Target=$target;Restore=[bool]$Restore};return}
if(-not $Restore -and -not(Test-Path -LiteralPath $statePath)){
    New-Item -ItemType Directory -Path $backupRoot -Force | Out-Null
    Copy-Item -LiteralPath $target -Destination $backup
    $state=[pscustomobject]@{originalSha256=(FileHash $backup);patchedSha256=$patch.sha256;version=$patch.version;release=$patch.release}
}
$temporary=$target+'.zh-cn-new'
try {
    Copy-Item -LiteralPath $source -Destination $temporary -Force
    Move-Item -LiteralPath $temporary -Destination $target -Force
    if((FileHash $target) -ne (FileHash $source)){throw 'Installed checksum mismatch'}
    if(-not $Restore){
        $state.patchedSha256=$patch.sha256
        $state.release=$patch.release
        $state | ConvertTo-Json | Set-Content -LiteralPath $statePath -Encoding utf8
    }
} catch {
    if(-not $Restore -and (Test-Path -LiteralPath $backup)){Copy-Item -LiteralPath $backup -Destination $target -Force}
    throw
} finally {
    if(Test-Path -LiteralPath $temporary){Remove-Item -LiteralPath $temporary -Force}
}
Write-Output "$displayName $($patch.version): completed. Backup: $backup"
