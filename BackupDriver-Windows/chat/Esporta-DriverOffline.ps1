#requires -version 5.1
<#
.SYNOPSIS
    Esporta i driver di terze parti da un'installazione Windows offline.
.DESCRIPTION
    Cerca le unita' contenenti una struttura Windows valida, presenta un elenco
    numerato e usa DISM /Export-Driver sull'installazione scelta.
#>
[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'

function Test-IsAdministrator {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($identity)
    $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

function Request-Elevation {
    if (Test-IsAdministrator) { return }
    Write-Host 'Sono necessari i privilegi amministrativi. Confermare la richiesta UAC.' -ForegroundColor Yellow
    try {
        $arguments = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ('"{0}"' -f $PSCommandPath))
        Start-Process powershell.exe -ArgumentList $arguments -Verb RunAs
    } catch {
        Write-Error "Elevazione non riuscita: $($_.Exception.Message)"
    }
    exit
}

function Test-OfflineWindowsRoot {
    param([Parameter(Mandatory)][string]$Root)
    # SYSTEM identifica il registro; FileRepository e' il deposito dei driver.
    (Test-Path (Join-Path $Root 'Windows\System32\Config\SYSTEM') -PathType Leaf) -and
    (Test-Path (Join-Path $Root 'Windows\System32\DriverStore\FileRepository') -PathType Container)
}

function Get-WindowsVersionLabel {
    param([Parameter(Mandatory)][string]$Root)
    try {
        $value = [Diagnostics.FileVersionInfo]::GetVersionInfo(
            (Join-Path $Root 'Windows\System32\ntoskrnl.exe')
        ).ProductVersion
        if ($value) { return $value }
    } catch { }
    'Versione non rilevata'
}

function Get-OfflineWindowsInstallations {
    $onlineRoot = if ($env:SystemDrive) {
        ([IO.Path]::GetFullPath($env:SystemDrive + '\')).TrimEnd('\')
    } else { '' }
    $results = @()
    foreach ($drive in (Get-PSDrive -PSProvider FileSystem | Sort-Object Name)) {
        if ($drive.Root -notmatch '^[A-Za-z]:\\$') { continue }
        $root = $drive.Root
        if (([IO.Path]::GetFullPath($root)).TrimEnd('\') -ieq $onlineRoot) { continue }
        try {
            if (-not (Test-OfflineWindowsRoot $root)) { continue }
            $label = '(senza etichetta)'
            $sizeGB = $null
            $freeGB = $null
            try {
                $disk = Get-CimInstance Win32_LogicalDisk -Filter ("DeviceID='{0}:'" -f $drive.Name)
                if ($disk.VolumeName) { $label = [string]$disk.VolumeName }
                $sizeGB = [math]::Round($disk.Size / 1GB, 1)
                $freeGB = [math]::Round($disk.FreeSpace / 1GB, 1)
            } catch {
                try {
                    $info = New-Object IO.DriveInfo($root)
                    if ($info.VolumeLabel) { $label = $info.VolumeLabel }
                    $sizeGB = [math]::Round($info.TotalSize / 1GB, 1)
                    $freeGB = [math]::Round($info.AvailableFreeSpace / 1GB, 1)
                } catch { }
            }
            $results += [pscustomobject]@{
                Root = $root
                Label = $label
                Version = Get-WindowsVersionLabel $root
                SizeGB = $sizeGB
                FreeGB = $freeGB
            }
        } catch {
            # Le unita' non accessibili o BitLocker bloccate vengono ignorate.
        }
    }
    @($results)
}

function Select-OfflineInstallation {
    param([Parameter(Mandatory)][array]$Installations)
    Write-Host ''
    Write-Host 'Installazioni Windows offline rilevate:' -ForegroundColor Cyan
    for ($i = 0; $i -lt $Installations.Count; $i++) {
        $item = $Installations[$i]
        $space = if ($null -ne $item.SizeGB) {
            "dimensione $($item.SizeGB) GB; liberi $($item.FreeGB) GB"
        } else { 'dimensioni non disponibili' }
        Write-Host ("[{0}] {1}  {2} - {3} - {4}" -f ($i + 1), $item.Root, $item.Label, $item.Version, $space)
    }
    do {
        $answer = Read-Host "Selezionare 1-$($Installations.Count), oppure Q per uscire"
        if ($answer -match '^[Qq]$') { return $null }
        $number = 0
        if ([int]::TryParse($answer, [ref]$number) -and
            $number -ge 1 -and $number -le $Installations.Count) {
            return $Installations[$number - 1]
        }
        Write-Host 'Scelta non valida.' -ForegroundColor Yellow
    } while ($true)
}

function Select-FolderWithDialog {
    try {
        Add-Type -AssemblyName System.Windows.Forms
        $dialog = New-Object System.Windows.Forms.FolderBrowserDialog
        $dialog.Description = 'Selezionare la cartella in cui esportare i driver'
        $dialog.ShowNewFolderButton = $true
        if ($dialog.ShowDialog() -eq [System.Windows.Forms.DialogResult]::OK) {
            return $dialog.SelectedPath
        }
    } catch {
        Write-Host 'Finestra grafica non disponibile: digitare il percorso.' -ForegroundColor Yellow
    }
    $null
}

function Read-DestinationFolder {
    Write-Host ''
    Write-Host 'Premere INVIO per la scelta grafica, oppure digitare un percorso completo.' -ForegroundColor Cyan
    $path = Read-Host 'Destinazione'
    if ([string]::IsNullOrWhiteSpace($path)) {
        $path = Select-FolderWithDialog
        if (-not $path) { return $null }
    }
    try {
        $expanded = [Environment]::ExpandEnvironmentVariables($path.Trim().Trim('"'))
        $fullPath = [IO.Path]::GetFullPath($expanded).TrimEnd('\')
    } catch {
        Write-Host 'Percorso non valido.' -ForegroundColor Red
        return $null
    }
    if ($fullPath -match '^[A-Za-z]:$') {
        Write-Host 'Specificare una cartella, non la radice dell unita.' -ForegroundColor Red
        return $null
    }
    try {
        if (-not (Test-Path $fullPath)) {
            New-Item $fullPath -ItemType Directory -Force | Out-Null
        }
        if (-not (Test-Path $fullPath -PathType Container)) { throw 'Non e una cartella.' }
    } catch {
        Write-Host "Destinazione non utilizzabile: $($_.Exception.Message)" -ForegroundColor Red
        return $null
    }
    $fullPath
}

function Confirm-Choice {
    param([Parameter(Mandatory)][string]$Message)
    (Read-Host "$Message [S/N]") -match '^[SsYy]$'
}

function Invoke-DriverExport {
    param(
        [Parameter(Mandatory)][string]$ImageRoot,
        [Parameter(Mandatory)][string]$Destination
    )
    $logPath = Join-Path $Destination ("EsportazioneDriver_{0}.log" -f (Get-Date -Format 'yyyyMMdd_HHmmss'))
    $arguments = @("/Image:$ImageRoot", '/Export-Driver', "/Destination:$Destination")
    Write-Host ''
    Write-Host "Esportazione da $ImageRoot verso $Destination" -ForegroundColor Cyan
    Write-Host 'L operazione puo richiedere alcuni minuti...'
    & dism.exe @arguments 2>&1 | Tee-Object -FilePath $logPath
    $exitCode = $LASTEXITCODE
    if ($exitCode -in 0, 3010) {
        $count = @(Get-ChildItem $Destination -Filter '*.inf' -File -Recurse -ErrorAction SilentlyContinue).Count
        Write-Host ''
        Write-Host "Esportazione completata. Pacchetti INF rilevati: $count" -ForegroundColor Green
        Write-Host "Log: $logPath"
        return $true
    }
    Write-Host ''
    Write-Host "Errore DISM $exitCode. Consultare: $logPath" -ForegroundColor Red
    $false
}

Request-Elevation
Clear-Host
Write-Host '============================================================' -ForegroundColor DarkCyan
Write-Host ' Esportazione driver da un sistema Windows offline' -ForegroundColor Cyan
Write-Host '============================================================' -ForegroundColor DarkCyan

$installations = @(Get-OfflineWindowsInstallations)
if ($installations.Count -eq 0) {
    Write-Host ''
    Write-Host 'Nessuna installazione Windows offline accessibile rilevata.' -ForegroundColor Yellow
    Write-Host 'Verificare che il volume sia collegato, montato e sbloccato.'
    exit 1
}
$selected = Select-OfflineInstallation $installations
if ($null -eq $selected) { exit 0 }
$destination = Read-DestinationFolder
if (-not $destination) { exit 0 }

if (([IO.Path]::GetPathRoot($selected.Root)).TrimEnd('\') -ieq
    ([IO.Path]::GetPathRoot($destination)).TrimEnd('\')) {
    Write-Host ''
    Write-Host 'ATTENZIONE: origine e destinazione sono sullo stesso volume.' -ForegroundColor Yellow
    Write-Host 'Per un disco danneggiato e preferibile usare un altro supporto.'
    if (-not (Confirm-Choice 'Continuare comunque?')) { exit 0 }
}
if (@(Get-ChildItem $destination -Force -ErrorAction SilentlyContinue).Count -gt 0) {
    Write-Host ''
    Write-Host 'La cartella di destinazione non e vuota.' -ForegroundColor Yellow
    if (-not (Confirm-Choice 'Aggiungere i driver alla cartella esistente?')) { exit 0 }
}
Write-Host ''
Write-Host "Sorgente    : $($selected.Root) ($($selected.Version))"
Write-Host "Destinazione: $destination"
if (-not (Confirm-Choice 'Avviare l esportazione?')) { exit 0 }
if (Invoke-DriverExport $selected.Root $destination) { exit 0 }
exit 2
