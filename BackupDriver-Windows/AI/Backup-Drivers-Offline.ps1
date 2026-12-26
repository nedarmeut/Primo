<#
.SYNOPSIS
    Backup dei driver da un sistema Windows OFFLINE con interfaccia grafica
    per la scelta della cartella di destinazione.
#>

# Carica l'assemblaggio per la GUI
Add-Type -AssemblyName System.Windows.Forms

# --- FUNZIONE DI SUPPORTO ---
function Get-FolderPath {
    $folderBrowser = New-Object System.Windows.Forms.FolderBrowserDialog
    $folderBrowser.Description = "Seleziona dove salvare i driver esportati"
    $folderBrowser.ShowNewFolderButton = $true
    $folderBrowser.RootFolder = "MyComputer"

    try {
        $result = $folderBrowser.ShowDialog()
        if ($result -eq [System.Windows.Forms.DialogResult]::OK) {
            return $folderBrowser.SelectedPath
        }
        else {
            Write-Host "`n[NOTA] Selezione grafica non completata." -ForegroundColor Gray
        }
    }
    catch {
        Write-Warning "Impossibile aprire la finestra di selezione grafica."
    }

    $path = Read-Host "`nInserisci il percorso di destinazione (es. D:\BackupDrivers)"
    $path = $path.Trim('"')
    if ([string]::IsNullOrWhiteSpace($path)) {
        $path = Join-Path $PSScriptRoot "DriverBackup_Offline_$(Get-Date -Format 'yyyyMMdd_HHmm')"
        Write-Host "Percorso predefinito utilizzato: $path" -ForegroundColor Yellow
    }
    return $path
}

# --- MAIN SCRIPT ---

# Controllo privilegi Amministratore
if (-NOT ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Warning "⚠️ Questo script deve essere eseguito come AMMINISTRATORE."
    pause
    return
}

Write-Host "`n=== BACKUP DRIVER DA SISTEMA OFFLINE ===" -ForegroundColor Cyan

# 1. Individua le unità disco fisse
$drives = Get-Volume | Where-Object { $_.DriveType -eq 'Fixed' }

if ($null -eq $drives) {
    Write-Error "Nessuna unità disco fissa rilevata."
    pause
    return
}

# 2. Mostra all'utente le unità disponibili (Scelta via tastiera, poiché l'utente è in WinPE/Ripristino)
Write-Host "`nUnità disco rilevate:" -ForegroundColor Yellow
$i = 0
foreach ($drive in $drives) {
    $i++
    Write-Host " [$i] Unità $($drive.DriveLetter): ($($drive.FileSystemLabel)) - $([math]::Round($drive.Size / 1GB, 1)) GB"
}

# 3. Richiedi scelta dell'unità Windows offline
$selection = 0
while ($selection -lt 1 -or $selection -gt $drives.Count) {
    $choice = Read-Host "`nSeleziona l'unità che contiene la cartella Windows [1-$($drives.Count)]"
    if ([int]::TryParse($choice, [ref]$selection) -and $selection -ge 1 -and $selection -le $drives.Count) {
        $selectedDrive = $drives[$selection - 1]
        $windowsPath = Join-Path "$($selectedDrive.DriveLetter):" "Windows"
        
        if (Test-Path $windowsPath) {
            Write-Host "✓ Cartella Windows trovata in: $windowsPath" -ForegroundColor Green
        }
        else {
            Write-Warning "⚠️ La cartella Windows NON esiste in $($selectedDrive.DriveLetter):\"
            $selection = 0
        }
    }
    else {
        Write-Host "Scelta non valida." -ForegroundColor Red
    }
}

$sourcePath = Join-Path "$($drives[$selection - 1].DriveLetter):" "Windows"

# 4. Richiesta cartella di destinazione (GUI con fallback)
Write-Host "`nScegli la cartella dove salvare i driver..." -ForegroundColor Cyan
$destination = Get-FolderPath

if ([string]::IsNullOrWhiteSpace($destination)) {
    Write-Warning "Nessuna destinazione valida specificata. Operazione annullata."
    pause
    return
}

# Crea la cartella se non esiste
if (-not (Test-Path $destination)) {
    try {
        New-Item -Path $destination -ItemType Directory -Force | Out-Null
        Write-Host "✓ Cartella creata: $destination" -ForegroundColor Green
    }
    catch {
        Write-Error "ERRORE: Impossibile creare la cartella di destinazione."
        pause
        return
    }
}
else {
    Write-Host "✓ Cartella di destinazione: $destination" -ForegroundColor Green
}

# 5. Esecuzione del backup tramite DISM
Write-Host "`nEsecuzione Backup via DISM (Offline Mode)..." -ForegroundColor Cyan
Write-Host "Sorgente:  $sourcePath" -ForegroundColor White
Write-Host "Destinazione: $destination" -ForegroundColor White
Write-Host ""

$dismArgs = "/Image:$sourcePath /Export-Driver `"$destination`""

try {
    # Eseguo dism.exe direttamente per garantire la compatibilità offline
    Start-Process dism.exe -ArgumentList $dismArgs -Wait -NoNewWindow -ErrorAction Stop
    Write-Host "`n=========================================" -ForegroundColor Green
    Write-Host "  [SUCCESSO]" -ForegroundColor Green
    Write-Host "  Driver esportati da $sourcePath a $destination" -ForegroundColor White
    Write-Host "=========================================" -ForegroundColor Green
}
catch {
    Write-Host "`n=========================================" -ForegroundColor Red
    Write-Host "  [ERRORE DURANTE IL BACKUP]" -ForegroundColor Red
    Write-Host "  Assicurati di aver selezionato correttamente l'unità Windows." -ForegroundColor White
    Write-Host "=========================================" -ForegroundColor Red
}

Write-Host "`nPremere un tasto per uscire..."
$null = [Console]::ReadKey()