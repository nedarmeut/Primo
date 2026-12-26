<#
.SYNOPSIS
    Backup dei driver da un sistema Windows OFFLINE.
.DESCRIPTION
    Individua le unità disco disponibili, permette all'utente di selezionare
    la partizione contenente la directory Windows, e utilizza DISM
    per esportare i driver.
#>

if (-NOT ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Warning "Questo script deve essere eseguito come AMMINISTRATORE."
    return
}

Write-Host "=== BACKUP DRIVER DA SISTEMA OFFLINE ===" -ForegroundColor Cyan

# 1. Individua le unità fisse disponibili
$drives = Get-Volume | Where-Object { $_.DriveType -eq 'Fixed' }

if ($null -eq $drives) {
    Write-Error "Nessuna unità disco fissa rilevata. Verifica l'installazione del sistema."
    return
}

# 2. Mostra all'utente le unità disponibili
Write-Host "`nUnità disco rilevate:" -ForegroundColor Yellow
$i = 0
foreach ($drive in $drives) {
    $i++
    Write-Host " [$i] Unità $($drive.DriveLetter): ($($drive.FileSystemLabel)) - $($drive.Size / 1GB -as [int]) GB"
}

# 3. Richiedi la scelta dell'unità
$selection = 0
while ($selection -lt 1 -or $selection -gt $drives.Count) {
    $choice = Read-Host "`nSeleziona l'unità che contiene la cartella Windows [1-$($drives.Count)]"
    if ([int]::TryParse($choice, [ref]$selection) -and $selection -ge 1 -and $selection -le $drives.Count) {
        # Validazione: controlla se esiste la cartella Windows sulla partizione selezionata
        $selectedDrive = $drives[$selection - 1]
        $windowsPath = Join-Path "$($selectedDrive.DriveLetter):" "Windows"
        
        if (Test-Path $windowsPath) {
            Write-Host "✓ Cartella Windows trovata in: $windowsPath" -ForegroundColor Green
        }
        else {
            Write-Warning "⚠️ Attenzione: La cartella Windows NON è stata trovata in $windowsPath. Verifica la scelta."
            $selection = 0 # Forza la ri-scelta
        }
    }
    else {
        Write-Host "Scelta non valida. Digita un numero tra 1 e $($drives.Count)." -ForegroundColor Red
    }
}

$sourcePath = Join-Path "$($drives[$selection - 1].DriveLetter):" "Windows"

# 4. Richiedi la cartella di destinazione
$destination = Read-Host "`nInserisci il percorso di destinazione per il salvataggio dei driver"

if ([string]::IsNullOrWhiteSpace($destination)) {
    $destination = Join-Path $PSScriptRoot "DriverBackup_Offline_$(Get-Date -Format 'yyyyMMdd_HHmm')"
    Write-Host "Utilizzo cartella predefinita: $destination" -ForegroundColor Yellow
}

if (-not (Test-Path $destination)) {
    New-Item -Path $destination -ItemType Directory -Force | Out-Null
}

# 5. Esecuzione del backup tramite DISM (sintassi offline)
Write-Host "`nEsecuzione Backup via DISM (Offline Mode)..." -ForegroundColor Cyan
Write-Host "Immagine sorgente: $sourcePath" -ForegroundColor White
Write-Host "Destinazione:     $destination" -ForegroundColor White

# Usiamo dism.exe direttamente per la sintassi offline perché Export-WindowsDriver di PowerShell 
# è ottimizzato per l'ONLINE, mentre la sintassi Offline di DISM è più robusta tramite CLI
$dismArgs = "/Image:$sourcePath /Export-Driver `"$destination`""

try {
    Start-Process dism.exe -ArgumentList $dismArgs -Wait -NoNewWindow
    Write-Host "`n[SUCCESSO]" -ForegroundColor Green
    Write-Host "Driver esportati con successo da $sourcePath a $destination" -ForegroundColor White
}
catch {
    Write-Host "`n[ERRORE]" -ForegroundColor Red
    Write-Error "Errore durante l'esecuzione di DISM: $($_.Exception.Message)"
}

Write-Host "`nPremere un tasto per uscire..."
$null = [Console]::ReadKey()