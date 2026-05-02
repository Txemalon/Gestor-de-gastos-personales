from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('wallets/', views.wallets, name='wallets'),
    path('new_transaction/', views.new_transaction, name='new_transaction'),
    path('add_wallet/', views.add_wallet, name='add_wallet'),
    path('edit_wallet/', views.edit_wallet, name='edit_wallet'),
    path('delete_wallet/', views.delete_wallet, name='delete_wallet'),
    
    # URLs para categorías
    path('categories/', views.categories, name='categories'),
    path('add_category/', views.add_category, name='add_category'),
    path('edit_category/', views.edit_category, name='edit_category'),
    path('delete_category/', views.delete_category, name='delete_category'),
    
    # URLs para transacciones
    path('transactions/', views.transactions, name='transactions'),
    path('add_transaction/', views.add_transaction, name='add_transaction'),
    path('edit_transaction/', views.edit_transaction, name='edit_transaction'),
    path('delete_transaction/', views.delete_transaction, name='delete_transaction'),
    
    # URL para configuración
    path('settings/', views.settings, name='settings'),
    path('clear_all_transactions/', views.clear_all_transactions, name='clear_all_transactions'),
    path('update_profile/', views.update_profile, name='update_profile'),
    
    # URL para autenticación
    path('register/', views.register, name='register'),
    
    # URL para reportes
    path('reports/', views.reports, name='reports'),
    
    # URLs para activos de inversión
    path('investment-assets/', views.investment_assets, name='investment_assets'),
    path('add-asset-value/', views.add_asset_value, name='add_asset_value'),
    path('asset-performance/<int:account_id>/', views.asset_performance, name='asset_performance'),
    
    # URLs para importación de transacciones desde Excel
    path('import_excel/', views.import_excel, name='import_excel'),
    path('process_excel/', views.process_excel, name='process_excel'),
    path('save_imported_transactions/', views.save_imported_transactions, name='save_imported_transactions'),
    path('get_categories/', views.get_categories, name='get_categories'),
    path('get_accounts/', views.get_accounts, name='get_accounts'),

    # path('complete/<int:task_id>/', views.complete_task, name='complete_task'),
    # path('incomplete/<int:task_id>/', views.incomplete_task, name='incomplete_task'),
    # path('delete/<int:task_id>/', views.delete_task, name='delete_task'),
    # path('edit/<int:task_id>/', views.edit_task, name='edit_task'),

]