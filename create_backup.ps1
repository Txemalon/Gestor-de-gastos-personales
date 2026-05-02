# Script para crear backup de la base de datos
# Uso: .\create_backup.ps1

# Crear carpeta de backups si no existe
if (!(Test-Path "backups")) {
    New-Item -ItemType Directory -Path "backups" -Force
    Write-Host "Carpeta 'backups' creada." -ForegroundColor Green
}

# Generar nombre del backup con timestamp
$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$backupName = "db_backup_$timestamp.sqlite3"
$sourcePath = "gestor_gastos\db.sqlite3"
$destinationPath = "backups\$backupName"

# Verificar que existe la base de datos original
if (Test-Path $sourcePath) {
    # Crear el backup
    Copy-Item $sourcePath $destinationPath
    Write-Host "Backup creado exitosamente: $backupName" -ForegroundColor Green
    
    # Mostrar información del backup
    $fileInfo = Get-Item $destinationPath
    Write-Host "Tamaño: $([math]::Round($fileInfo.Length / 1MB, 2)) MB" -ForegroundColor Cyan
    Write-Host "Ubicación: $destinationPath" -ForegroundColor Cyan
    
    # Listar todos los backups existentes
    Write-Host "`nBackups existentes:" -ForegroundColor Yellow
    Get-ChildItem "backups\*.sqlite3" | Sort-Object LastWriteTime -Descending | ForEach-Object {
        Write-Host "  $($_.Name) - $($_.LastWriteTime)" -ForegroundColor Gray
    }
} else {
    Write-Host "Error: No se encontró la base de datos en $sourcePath" -ForegroundColor Red
}

Write-Host "`nPresiona cualquier tecla para continuar..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")