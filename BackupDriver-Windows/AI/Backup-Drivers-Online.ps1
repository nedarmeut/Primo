<#
.SYNOPSIS
    Backup dei driver dal sistema operativo attualmente in esecuzione (ONLINE).
.DESCRIPTION
    Utilizza il comando PowerShell Export-WindowsDriver per esportare tutti i driver
    terze parti dal driver store di Windows in una cartella specificata dall'utente.
#>

# Assicurati di essere Administrator
if (-NOT ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Warning "Questo script deve essere eseguito come AMMINISTRATORE."
    return
}

Write-Host "=== BACKUP DRIVER DA SISTEMA ONLINE ===" -ForegroundColor Cyan

# 1. Richiedi la cartella di destinazione
$destination = Read-Host "Inserisci il percorso di destinazione (es. C:\BackupDrivers o D:\DriverBackup)"

# Se l'utente non specifica nulla, usa una cartella predefinita nella cartella corrente
if ([string]::IsNullOrWhiteSpace($destination)) {
    $destination = Join-Path $PSScriptRoot "DriverBackup_$(Get-Date -Format 'yyyyMMdd_HHmm')"
    Write-Host "Nessun percorso specificato. Utilizzo la cartella predefinita: $destination" -ForegroundColor Yellow
}

# 2. Crea la cartella di destinazione se non esiste
if (-not (Test-Path $destination)) {
    try {
        New-Item -Path $destination -ItemType Directory -Force | Out-Null
        Write-Host "Cartella creata: $destination" -ForegroundColor Green
    }
    catch {
        Write-Error "Impossibile creare la cartella di destinazione. Verifica i permessi."
        return
    }
}

# 3. Esecuzione del backup tramite DISM (Export-WindowsDriver)
Write-Host "Inizio esportazione dei driver (potrebbe richiedere diversi minuti)..." -ForegroundColor Cyan
Write-Progress -Activity "Backup Driver" -Status "Esportazione in corso..." -PercentComplete 0

try {
    # Export-WindowsDriver è il cmdlet PowerShell che interfaccia DISM per l'esportazione dei driver
    Export-WindowsDriver -Online -Destination $destination
    Write-Host "`n[SUCCESSO]" -ForegroundColor Green
    Write-Host "Tutti i driver sono stati salvati in: $destination" -ForegroundColor White
}
catch {
    Write-Host "`n[ERRORE]" -ForegroundColor Red
    Write-Error $_.Exception.Message
}

Write-Host "`nPremere un tasto per uscire..."
$null = [Console]::ReadKey()