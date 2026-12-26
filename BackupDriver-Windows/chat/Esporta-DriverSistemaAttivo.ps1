#requires -version 5.1
<#
.SYNOPSIS
    Esporta i driver di terze parti dal Windows attualmente in esecuzione.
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
    param([Parameter(Mandatory)][string]$Destination)
    $logPath = Join-Path $Destination ("EsportazioneDriver_{0}.log" -f (Get-Date -Format 'yyyyMMdd_HHmmss'))
    $arguments = @('/Online', '/Export-Driver', "/Destination:$Destination")
    Write-Host ''
    Write-Host "Esportazione verso $Destination" -ForegroundColor Cyan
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
Write-Host ' Esportazione driver dal sistema Windows attivo' -ForegroundColor Cyan
Write-Host '============================================================' -ForegroundColor DarkCyan

$destination = Read-DestinationFolder
if (-not $destination) { exit 0 }
if (@(Get-ChildItem $destination -Force -ErrorAction SilentlyContinue).Count -gt 0) {
    Write-Host ''
    Write-Host 'La cartella di destinazione non e vuota.' -ForegroundColor Yellow
    if (-not (Confirm-Choice 'Aggiungere i driver alla cartella esistente?')) { exit 0 }
}
Write-Host ''
Write-Host "Sistema      : $env:COMPUTERNAME - $([Environment]::OSVersion.VersionString)"
Write-Host "Destinazione: $destination"
if (-not (Confirm-Choice 'Avviare l esportazione?')) { exit 0 }
if (Invoke-DriverExport $destination) { exit 0 }
exit 2

