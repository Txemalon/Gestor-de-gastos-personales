#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Launcher para Gestor de Gastos
Este script inicia automáticamente el servidor Django y abre el navegador
"""

import os
import sys
import time
import threading
import webbrowser
import subprocess
import requests
from pathlib import Path
import io

# Configurar stdin/stdout/stderr para modo windowed
if getattr(sys, 'frozen', False):
    # Si estamos en un ejecutable sin consola, redirigir streams
    if sys.stdin is None:
        sys.stdin = io.StringIO()
    if sys.stdout is None:
        sys.stdout = io.StringIO()
    if sys.stderr is None:
        sys.stderr = io.StringIO()

# Configuración
PORT = 8000
HOST = '127.0.0.1'
URL = f'http://{HOST}:{PORT}'

def find_manage_py():
    """Encuentra la ruta de manage.py"""
    if getattr(sys, 'frozen', False):
        # Si estamos ejecutando desde un ejecutable PyInstaller
        bundle_dir = sys._MEIPASS
        manage_path = os.path.join(bundle_dir, 'manage.py')
        if os.path.exists(manage_path):
            return manage_path
        manage_path = os.path.join(bundle_dir, 'gestor_gastos', 'manage.py')
        if os.path.exists(manage_path):
            return manage_path
    else:
        # Si estamos ejecutando desde código fuente
        current_dir = os.path.dirname(os.path.abspath(__file__))
        manage_path = os.path.join(current_dir, 'gestor_gastos', 'manage.py')
        
        if os.path.exists(manage_path):
            return manage_path
        
        # Si no está en gestor_gastos, buscar en el directorio actual
        manage_path = os.path.join(current_dir, 'manage.py')
        if os.path.exists(manage_path):
            return manage_path
    
    return None

def get_project_root():
    """Obtiene la ruta raíz del proyecto"""
    current_dir = Path(__file__).parent.absolute()
    return current_dir

def check_server_ready(max_attempts=30):
    """Verifica si el servidor está listo para recibir conexiones"""
    import urllib.request
    import urllib.error
    
    for attempt in range(max_attempts):
        try:
            urllib.request.urlopen(URL, timeout=1)
            return True
        except (urllib.error.URLError, ConnectionError):
            time.sleep(1)
    return False

def is_server_running():
    """Verifica si el servidor ya está corriendo"""
    try:
        import urllib.request
        urllib.request.urlopen(URL, timeout=2)
        return True
    except:
        return False

def open_browser():
    """Abre el navegador después de que el servidor esté listo"""
    if not getattr(sys, 'frozen', False):
        print("Esperando a que el servidor esté listo...")
    
    if check_server_ready():
        if not getattr(sys, 'frozen', False):
            print(f"Abriendo navegador en {URL}")
        webbrowser.open(URL)
    else:
        if not getattr(sys, 'frozen', False):
            print("El servidor tardó demasiado en iniciarse. Abre manualmente:", URL)

def start_django_server():
    """Inicia el servidor Django"""
    try:
        # Configurar Django
        import django
        from django.conf import settings
        from django.core.management import execute_from_command_line
        
        if getattr(sys, 'frozen', False):
            # Si estamos en un ejecutable, configurar las rutas
            bundle_dir = sys._MEIPASS
            settings_module = 'gestor_gastos.settings'
        else:
            # Si estamos en desarrollo
            project_dir = os.path.join(os.path.dirname(__file__), 'gestor_gastos')
            os.chdir(project_dir)
            settings_module = 'gestor_gastos.settings'
        
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', settings_module)
        django.setup()
        
        # Solo mostrar mensajes si no estamos en modo windowed
        if not getattr(sys, 'frozen', False):
            print("="*50)
            print("    GESTOR DE GASTOS - INICIANDO...")
            print("="*50)
            print(f"Servidor iniciándose en: {URL}")
            print("Presiona Ctrl+C para detener el servidor")
            print("="*50)
        
        # Programar la apertura del navegador en un hilo separado
        browser_thread = threading.Thread(target=open_browser, daemon=True)
        browser_thread.start()
        
        # Iniciar el servidor directamente
        execute_from_command_line(['manage.py', 'runserver', f'{HOST}:{PORT}', '--noreload'])
        
    except KeyboardInterrupt:
        if not getattr(sys, 'frozen', False):
            print("\n\nServidor detenido por el usuario.")
    except Exception as e:
        if not getattr(sys, 'frozen', False):
            print(f"Error al iniciar el servidor: {e}")
            input("Presiona Enter para cerrar...")
        else:
            # En modo windowed, simplemente salir silenciosamente
            pass

def main():
    """Función principal"""
    try:
        # Verificar si el servidor ya está corriendo
        if is_server_running():
            if not getattr(sys, 'frozen', False):
                print(f"El servidor ya está corriendo en {URL}")
                print("Abriendo navegador...")
            # Solo abrir el navegador si el servidor ya existe
            webbrowser.open(URL)
            return
        
        # Si no está corriendo, iniciar el servidor
        start_django_server()
    except Exception as e:
        if not getattr(sys, 'frozen', False):
            print(f"Error crítico: {e}")
            input("Presiona Enter para cerrar...")
        else:
            # En modo windowed, simplemente salir silenciosamente
            pass

if __name__ == '__main__':
    main()