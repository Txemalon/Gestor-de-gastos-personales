# Gestor de Gastos Personales

Aplicacion web de finanzas personales construida con Django. Permite gestionar cuentas, registrar ingresos/gastos, realizar transferencias entre cuentas, hacer seguimiento de inversiones y generar reportes financieros.

## Funcionalidades

- **Dashboard** - Vista general con capital total, resumen de cuentas y acciones rapidas para registrar ingresos, gastos y transferencias
- **Wallets** - Gestion de multiples cuentas/carteras (bancos, exchanges, efectivo...) con logos personalizados
- **Transacciones** - Registro detallado de ingresos y gastos con categorias, paginacion y filtros
- **Transferencias** - Transferencias entre cuentas con actualizacion automatica de saldos
- **Categorias** - Sistema de categorias personalizables (ingresos, gastos, transferencias)
- **Inversiones** - Seguimiento de activos de inversion con registro de valores historicos y calculo de rentabilidad
- **Reportes** - Informes financieros con graficos y analisis de gastos por categoria
- **Importacion Excel** - Importacion masiva de transacciones desde archivos Excel/CSV con clasificacion automatica por categoria
- **Tema claro/oscuro** - Interfaz con soporte para modo light y dark
- **Perfiles de usuario** - Sistema de autenticacion con perfiles personalizables (nombre, profesion, foto)

## Tech Stack

- **Backend**: Python 3 + Django 5.2
- **Base de datos**: SQLite
- **Frontend**: HTML, CSS, JavaScript (vanilla)
- **Librerias**: pandas, openpyxl, xlrd (importacion Excel), Pillow (imagenes)

## Instalacion

```bash
# Clonar el repositorio
git clone https://github.com/Txemalon/Gestor-de-gastos-personales.git
cd Gestor-de-gastos-personales

# Crear entorno virtual
python -m venv .venv
source .venv/bin/activate  # En Windows: .venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Aplicar migraciones
cd gestor_gastos
python manage.py migrate

# Crear superusuario
python manage.py createsuperuser

# Ejecutar servidor
python manage.py runserver
```

La aplicacion estara disponible en `http://127.0.0.1:8000/`

## Estructura del Proyecto

```
gestor_gastos/
├── gestor_gastos/          # Configuracion Django (settings, urls, wsgi)
├── finanzas/               # App principal
│   ├── models.py           # Modelos: Category, Account, Transaction, AccountTransfer, AssetValue, UserProfile
│   ├── views.py            # Vistas y logica de negocio
│   ├── urls.py             # Rutas de la aplicacion
│   ├── forms.py            # Formularios Django
│   ├── templates/          # Templates HTML
│   │   ├── finanzas/       # Dashboard, wallets, transactions, reports, etc.
│   │   └── registration/   # Login y registro
│   ├── static/finanzas/    # CSS, JS e imagenes
│   │   ├── css/            # Estilos (dark/light themes)
│   │   └── js/             # JavaScript por modulo
│   └── migrations/         # Migraciones de base de datos
├── static/                 # Archivos estaticos globales
├── media/                  # Archivos subidos (logos, avatares)
└── manage.py
```

## Screenshots

> Proximamente

## Uso

1. Registrate o inicia sesion
2. Crea tus cuentas/wallets (banco, efectivo, exchanges...)
3. Registra transacciones manualmente o importa desde Excel
4. Consulta el dashboard para ver tu situacion financiera
5. Genera reportes para analizar tus patrones de gasto

## Licencia

MIT
