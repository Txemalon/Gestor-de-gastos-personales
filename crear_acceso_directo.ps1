# Script para crear acceso directo en el escritorio
$WshShell = New-Object -comObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("$env:USERPROFILE\Desktop\Gestor de Gastos.lnk")
$Shortcut.TargetPath = "$PSScriptRoot\dist\GestorGastos.exe"
$Shortcut.WorkingDirectory = "$PSScriptRoot\dist"
$Shortcut.Description = "Gestor de Gastos - Aplicación de finanzas personales"
$Shortcut.Save()

Write-Host "Acceso directo creado en el escritorio: 'Gestor de Gastos.lnk'" -ForegroundColor Green