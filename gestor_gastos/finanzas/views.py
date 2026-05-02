from django.http import HttpResponseNotAllowed, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Category, Account, Transaction, AccountTransfer, AssetValue, UserProfile
from django.db.models import Sum, Q
from datetime import datetime
from decimal import Decimal
from django.core.paginator import Paginator
import re
import unicodedata


CATEGORY_KEYWORDS_BY_TYPE = {
    "expense": [
        (43, "Bizums", ["bizum"]),
        (14, "Entretenimiento", ["espectaculos", "museos", "deportes", "cine", "teatro", "concierto", "ocio", "entretenimiento"]),
        (40, "Suscripciones", ["prime video", "netflix", "spotify", "paypal", "suscripciones"]),
        (12, "Restaurantes", ["restaurante", "restaurantes"]),
        (44, "Supermercados", ["supermercados", "mercadona", "carrefour", "lidl", "dia", "consum", "golos"]),
        (19, "Alimentación", ["comida", "bar"]),
        (9,  "Transporte", ["transporte", "alquiler de vehiculos", "gasolina", "parking", "taxi", "metro", "autobus"]),
        (10, "Compras Online", ["compras a distancia", "amazon", "online"]),
        (11, "Viajes", ["agencias de viaje", "hotel", "vuelo", "booking"]),
        (13, "Salud", ["farmacia", "medico", "hospital"]),
        (15, "Servicios", ["telefono", "internet", "luz", "agua", "gas"]),
        (24, "Ropa", ["ropa", "vestir"]),
        (7,  "Tabaco", ["estanco"]),
        (25, "Educación", ["educacion", "universidad", "curso"]),
    ],
    "income": [
        (16, "Salario", ["nomina", "salario", "sueldo"]),
        (30, "Freelance", ["freelance", "trabajo"]),
        (31, "Inversiones", ["inversion", "dividendo"]),
        (17, "Transferencias Recibidas", ["transferencia", "traspaso", "transfer"]),
        (45, "Bizums", ["bizum"]),
    ],
    "transfer": [
        # Limita la búsqueda solo a categorías de transferencia
        (17, "Transferencias Recibidas", ["transferencia", "traspaso", "transfer"]),
    ],
}

DEFAULT_CATEGORY_BY_TYPE = {
    "expense": (42, "Sin categoría"),
    "income":  (46, "Sin categoría"),
    "transfer": (17, "Transferencias Recibidas"),  # fallback razonable para transfer
}


@login_required
def dashboard(request):
    
    total_capital = round(Account.objects.aggregate(total=Sum('balance'))['total'] or 0, 2)
    accounts = Account.objects.order_by('-balance')
    today = datetime.today()
    account_data = []
    for acc in accounts:
        income = Transaction.objects.filter(
            account = acc,
            category__type='income',
            transaction_date__year=today.year,
            transaction_date__month=today.month
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        expense = Transaction.objects.filter(
            account=acc,
            category__type='expense',
            transaction_date__year=today.year,
            transaction_date__month=today.month
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        account_data.append({
            'account': acc,
            'income': income,
            'expense': expense,
        })
    
    income_categories = Category.objects.filter(type='income')
    expense_categories = Category.objects.filter(type='expense')

    return render(request, 'finanzas/dashboard.html', {
        'total_capital': total_capital,
        'account_data': account_data,
        'income_categories': income_categories,
        'expense_categories': expense_categories,
        'active_page': 'dashboard',
    })
    
@login_required
def wallets(request):
    
    total_capital = round(Account.objects.aggregate(total=Sum('balance'))['total'] or 0, 2)
    accounts = Account.objects.order_by('-balance')
    today = datetime.today()
    account_data = []
    for acc in accounts:
        income = Transaction.objects.filter(
            account = acc,
            category__type='income',
            transaction_date__year=today.year,
            transaction_date__month=today.month
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        expense = Transaction.objects.filter(
            account=acc,
            category__type='expense',
            transaction_date__year=today.year,
            transaction_date__month=today.month
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        account_data.append({
            'account': acc,
            'income': income,
            'expense': expense,
        })
    
    spent_categories = Category.objects.filter(type='account')

    return render(request, 'finanzas/wallets.html', {
        'total_capital': total_capital,
        'account_data': account_data,
        'spent_categories': spent_categories,
        'active_page': 'wallets',
    })
    
@login_required
def new_transaction(request):
    
    if request.method == 'POST':
        type_transaction = request.POST.get('type')
        account_origen_id = request.POST.get('account_origen')
        account_destino_id = request.POST.get('account_destino')
        amount = request.POST.get('amount')
        date = request.POST.get('transaction_date')
        category_id = request.POST.get('category')
        description = request.POST.get('description')
        
        try:
            # Validar campos obligatorios
            if not account_origen_id or not amount or not date:
                return redirect('/')
                
            account_origen = Account.objects.get(id=account_origen_id)
            
            # Para ingresos y gastos necesitamos categoría
            if type_transaction in ['income', 'expense']:
                if not category_id:
                    return redirect('/')
                category = Category.objects.get(id=category_id)
            
            # Para transferencias necesitamos cuenta destino
            if type_transaction == 'transfer':
                if not account_destino_id:
                    return redirect('/')
                account_destino = Account.objects.get(id=account_destino_id)
                
        except (Category.DoesNotExist, Account.DoesNotExist):
            return redirect('/')
        
        if(type_transaction == 'income'):
            Transaction.objects.create(account=account_origen, category=category, amount=amount, transaction_date=date, description=description)
            account_origen.balance = account_origen.balance + Decimal(amount)
            account_origen.save()
        elif(type_transaction == 'expense'):
            Transaction.objects.create(account=account_origen, category=category, amount=amount, transaction_date=date, description=description)
            account_origen.balance = account_origen.balance - Decimal(amount)
            account_origen.save()
        elif(type_transaction == 'transfer'):
            AccountTransfer.objects.create(from_account=account_origen, to_account=account_destino, amount=amount, transfer_date=date, description=description)
            account_origen.balance = account_origen.balance - Decimal(amount)
            account_origen.save()
            account_destino.balance = account_destino.balance + Decimal(amount)
            account_destino.save()
        return redirect('/')
    
    return redirect('/')


@login_required
def add_wallet(request):
    
    if request.method == 'POST':
        wallet_name = request.POST.get('wallet_name')
        balance = request.POST.get('balance')
        category_id = request.POST.get('category')
        logo = request.FILES.get('logo')
        
        try:
            if(category_id):
                category = Category.objects.get(id=category_id)
        except (Category.DoesNotExist, Account.DoesNotExist):
            return redirect('/wallets')
        
        try:
            Account.objects.create(
                name=wallet_name, 
                balance=balance, 
                category=category,
                logo=logo
            )
        except:
            return redirect('/wallets')
        
    return redirect('/wallets')

@login_required
def edit_wallet(request):
    if request.method == 'POST':
        wallet_id = request.POST.get('wallet_id')
        wallet_name = request.POST.get('wallet_name')
        balance = request.POST.get('balance')
        category_id = request.POST.get('category')
        logo = request.FILES.get('logo')
        
        try:
            wallet = Account.objects.get(id=wallet_id)
            category = Category.objects.get(id=category_id)
            
            wallet.name = wallet_name
            wallet.balance = balance
            wallet.category = category
            
            # Solo actualizar el logo si se proporciona uno nuevo
            if logo:
                wallet.logo = logo
                
            wallet.save()
        except (Account.DoesNotExist, Category.DoesNotExist):
            return redirect('/wallets')
    
    return redirect('/wallets')

@login_required
def delete_wallet(request):
    if request.method == 'POST':
        wallet_id = request.POST.get('wallet_id')
        
        try:
            wallet = Account.objects.get(id=wallet_id)
            wallet.delete()
        except Account.DoesNotExist:
            return redirect('/wallets')
    
    return redirect('/wallets')


@login_required
def categories(request):
    """Vista para mostrar todas las categorías organizadas por tipo"""
    account_categories = Category.objects.filter(type='account').order_by('name')
    income_categories = Category.objects.filter(type='income').order_by('name')
    expense_categories = Category.objects.filter(type='expense').order_by('name')

    return render(request, 'finanzas/categories.html', {
        'account_categories': account_categories,
        'income_categories': income_categories,
        'expense_categories': expense_categories,
        'active_page': 'categories',
    })


@login_required
def add_category(request):
    """Vista para agregar una nueva categoría"""
    if request.method == 'POST':
        category_name = request.POST.get('category_name')
        category_type = request.POST.get('category_type')
        
        if category_name and category_type:
            try:
                Category.objects.create(name=category_name, type=category_type)
            except Exception as e:
                # En caso de error (ej: nombre duplicado), redirigir sin crear
                pass
    
    return redirect('/categories')


@login_required
def transactions(request):
    """Vista para mostrar todas las transacciones con filtros y búsqueda"""
    # Obtener parámetros de filtro
    search_query = request.GET.get('search', '')
    month_filter = request.GET.get('month', '')
    year_filter = request.GET.get('year', '')
    
    # Obtener fecha actual para filtros por defecto
    today = datetime.today()
    current_month = today.month
    current_year = today.year
    
    # Si no se especifica mes/año, usar el actual
    if not month_filter:
        month_filter = str(current_month)
    if not year_filter:
        year_filter = str(current_year)
    
    # Construir queryset base
    transactions_queryset = Transaction.objects.select_related('account', 'category').all()
    
    # Aplicar filtros de fecha
    if month_filter and year_filter:
        transactions_queryset = transactions_queryset.filter(
            transaction_date__month=int(month_filter),
            transaction_date__year=int(year_filter)
        )
    
    # Aplicar búsqueda por descripción o cantidad
    if search_query:
        transactions_queryset = transactions_queryset.filter(
            Q(description__icontains=search_query) |
            Q(amount__icontains=search_query) |
            Q(account__name__icontains=search_query) |
            Q(category__name__icontains=search_query)
        )
    
    # Ordenar por fecha descendente
    transactions_queryset = transactions_queryset.order_by('-transaction_date', '-id')
    
    # Separar por tipo de categoría
    income_transactions = transactions_queryset.filter(category__type='income')
    expense_transactions = transactions_queryset.filter(category__type='expense')
    
    # Paginación
    paginator_income = Paginator(income_transactions, 10)
    paginator_expense = Paginator(expense_transactions, 10)
    
    page_income = request.GET.get('page_income', 1)
    page_expense = request.GET.get('page_expense', 1)
    
    income_page_obj = paginator_income.get_page(page_income)
    expense_page_obj = paginator_expense.get_page(page_expense)
    
    # Obtener años disponibles para el filtro
    available_years = Transaction.objects.dates('transaction_date', 'year').distinct()
    # Convertir a lista de años enteros
    available_years = [date.year for date in available_years]
    
    # Obtener categorías para los modales
    income_categories = Category.objects.filter(type='income')
    expense_categories = Category.objects.filter(type='expense')
    accounts = Account.objects.all()
    
    context = {
        'income_transactions': income_page_obj,
        'expense_transactions': expense_page_obj,
        'search_query': search_query,
        'month_filter': int(month_filter) if month_filter else current_month,
        'year_filter': int(year_filter) if year_filter else current_year,
        'available_years': available_years,
        'current_month': current_month,
        'current_year': current_year,
        'income_categories': income_categories,
        'expense_categories': expense_categories,
        'accounts': accounts,
        'active_page': 'transactions',
    }
    
    return render(request, 'finanzas/transactions.html', context)


@login_required
def add_transaction(request):
    """Vista para agregar una nueva transacción"""
    if request.method == 'POST':
        account_id = request.POST.get('account_id')
        category_id = request.POST.get('category_id')
        amount = request.POST.get('amount')
        transaction_date = request.POST.get('transaction_date')
        description = request.POST.get('description', '')
        
        try:
            account = Account.objects.get(id=account_id)
            category = Category.objects.get(id=category_id)
            
            # Crear la transacción
            Transaction.objects.create(
                account=account,
                category=category,
                amount=Decimal(amount),
                transaction_date=transaction_date,
                description=description
            )
            
            # Actualizar balance de la cuenta
            if category.type == 'income':
                account.balance += Decimal(amount)
            elif category.type == 'expense':
                account.balance -= Decimal(amount)
            account.save()
            
        except (Account.DoesNotExist, Category.DoesNotExist, ValueError):
            pass
    
    return redirect('/transactions')


@login_required
def edit_transaction(request):
    """Vista para editar una transacción existente"""
    if request.method == 'POST':
        transaction_id = request.POST.get('transaction_id')
        account_id = request.POST.get('account_id')
        category_id = request.POST.get('category_id')
        amount = request.POST.get('amount')
        transaction_date = request.POST.get('transaction_date')
        description = request.POST.get('description', '')
        
        try:
            transaction = Transaction.objects.get(id=transaction_id)
            old_account = transaction.account
            old_category = transaction.category
            old_amount = transaction.amount
            
            new_account = Account.objects.get(id=account_id)
            new_category = Category.objects.get(id=category_id)
            new_amount = Decimal(amount)
            
            # Revertir el efecto de la transacción anterior
            if old_category and old_category.type == 'income':
                old_account.balance -= old_amount
            elif old_category and old_category.type == 'expense':
                old_account.balance += old_amount
            old_account.save()
            
            # Actualizar la transacción
            transaction.account = new_account
            transaction.category = new_category
            transaction.amount = new_amount
            transaction.transaction_date = transaction_date
            transaction.description = description
            transaction.save()
            
            # Aplicar el efecto de la nueva transacción
            if new_category.type == 'income':
                new_account.balance += new_amount
            elif new_category.type == 'expense':
                new_account.balance -= new_amount
            new_account.save()
            
        except (Transaction.DoesNotExist, Account.DoesNotExist, Category.DoesNotExist, ValueError):
            pass
    
    return redirect('/transactions')


@login_required
def delete_transaction(request):
    """Vista para eliminar una transacción"""
    if request.method == 'POST':
        transaction_id = request.POST.get('transaction_id')
        
        try:
            transaction = Transaction.objects.get(id=transaction_id)
            account = transaction.account
            category = transaction.category
            amount = transaction.amount
            
            # Revertir el efecto en el balance
            if category and category.type == 'income':
                account.balance -= amount
            elif category and category.type == 'expense':
                account.balance += amount
            account.save()
            
            # Eliminar la transacción
            transaction.delete()
            
        except Transaction.DoesNotExist:
            pass
    
    return redirect('/transactions')


@login_required
def edit_category(request):
    """Vista para editar una categoría existente"""
    if request.method == 'POST':
        category_id = request.POST.get('category_id')
        category_name = request.POST.get('category_name')
        category_type = request.POST.get('category_type')
        
        try:
            category = Category.objects.get(id=category_id)
            category.name = category_name
            category.type = category_type
            category.save()
        except Category.DoesNotExist:
            pass
    
    return redirect('/categories')


@login_required
def delete_category(request):
    """Vista para eliminar una categoría"""
    if request.method == 'POST':
        category_id = request.POST.get('category_id')
        
        try:
            category = Category.objects.get(id=category_id)
            # Verificar si la categoría está siendo usada
            if category.type == 'account':
                if category.accounts.exists():
                    # No eliminar si hay wallets usando esta categoría
                    return redirect('/categories')
            else:
                if category.transactions.exists():
                    # No eliminar si hay transacciones usando esta categoría
                    return redirect('/categories')
            
            category.delete()
        except Category.DoesNotExist:
            pass
    
    return redirect('/categories')

@login_required
def settings(request):
    return render(request, 'finanzas/settings.html', {
        'active_page': 'settings',
    })

@login_required
def clear_all_transactions(request):
    """Vista para eliminar todas las transacciones y resetear balances de cuentas"""
    if request.method == 'POST':
        try:
            # Eliminar todas las transacciones
            Transaction.objects.all().delete()
            
            # Eliminar todas las transferencias entre cuentas
            AccountTransfer.objects.all().delete()
            
            # Eliminar todos los valores de activos de inversión
            AssetValue.objects.all().delete()
            
            # Resetear el balance de todas las cuentas a 0
            Account.objects.update(balance=Decimal('0.00'))
            
            return JsonResponse({'success': True, 'message': 'Todas las transacciones, transferencias y valores de activos han sido eliminados y los balances reseteados.'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': f'Error al eliminar transacciones: {str(e)}'})
    
    return JsonResponse({'success': False, 'message': 'Método no permitido'})

@login_required
def update_profile(request):
    """Vista para actualizar el perfil del usuario"""
    if request.method == 'POST':
        try:
            # Obtener o crear el perfil del usuario
            user_profile, created = UserProfile.objects.get_or_create(
                user=request.user if request.user.is_authenticated else None
            )
            
            # Actualizar los campos del perfil
            user_profile.name = request.POST.get('name', user_profile.name)
            user_profile.profession = request.POST.get('profession', user_profile.profession)
            
            # Manejar la imagen de perfil si se subió una nueva
            if 'profile_image' in request.FILES:
                user_profile.profile_image = request.FILES['profile_image']
            
            user_profile.save()
            
            return JsonResponse({
                'success': True, 
                'message': 'Perfil actualizado correctamente',
                'name': user_profile.name,
                'profession': user_profile.profession,
                'profile_image_url': user_profile.profile_image_url
            })
        except Exception as e:
            return JsonResponse({'success': False, 'message': f'Error al actualizar perfil: {str(e)}'})
    
    return JsonResponse({'success': False, 'message': 'Método no permitido'})


@login_required
def save_imported_transactions(request):
    """Vista para guardar las transacciones importadas"""
    if request.method == 'POST':
        try:
            # Obtener datos de la solicitud
            transactions_data = request.POST.get('transactions')
            transfers_data = request.POST.get('transfers')  # Nuevos datos para transferencias
            account_id = request.POST.get('account_id')
            
            if not account_id:
                return JsonResponse({'success': False, 'message': 'Datos incompletos'})
            
            import json
            account = Account.objects.get(id=account_id)
            
            # Procesar transacciones normales (ingresos, gastos, transferencias categorizadas)
            if transactions_data:
                transactions = json.loads(transactions_data)
                for transaction in transactions:
                    # Obtener datos
                    date = transaction.get('date')
                    description = transaction.get('description', '')
                    amount = Decimal(str(transaction.get('amount', 0)))
                    category_id = transaction.get('category_id')
                    
                    if not date or not amount or not category_id:
                        continue
                    
                    try:
                        category = Category.objects.get(id=category_id)
                        
                        # Crear la transacción normal
                        Transaction.objects.create(
                            account=account,
                            category=category,
                            amount=amount,
                            transaction_date=date,
                            description=description
                        )
                        
                        # Actualizar balance de la cuenta
                        if category.type == 'income':
                            account.balance += amount
                        elif category.type == 'expense':
                            account.balance -= amount
                        # Las transferencias categorizadas (tipo 'transaccion') no afectan el balance
                        # ya que representan movimientos entre cuentas
                        
                    except Category.DoesNotExist:
                        continue
            
            # Procesar transferencias entre cuentas (van a account_transfers)
            if transfers_data:
                transfers = json.loads(transfers_data)
                for transfer in transfers:
                    # Obtener datos
                    date = transfer.get('date')
                    description = transfer.get('description', '')
                    amount = Decimal(str(transfer.get('amount', 0)))
                    from_account_id = transfer.get('from_account_id')
                    to_account_id = transfer.get('to_account_id')
                    
                    if not date or not amount or not from_account_id or not to_account_id:
                        continue
                    
                    try:
                        from_account = Account.objects.get(id=from_account_id)
                        to_account = Account.objects.get(id=to_account_id)
                        
                        # Crear la transferencia entre cuentas
                        AccountTransfer.objects.create(
                            from_account=from_account,
                            to_account=to_account,
                            amount=amount,
                            transfer_date=date,
                            description=description
                        )
                        
                        # Actualizar balances de ambas cuentas
                        from_account.balance -= amount
                        to_account.balance += amount
                        from_account.save()
                        to_account.save()
                        
                        # Recargar desde la base de datos para verificar
                        from_account.refresh_from_db()
                        to_account.refresh_from_db()

                        
                    except Account.DoesNotExist:
                        continue
            
            # Las cuentas ya se han guardado individualmente en las transferencias
            
            return JsonResponse({'success': True, 'message': 'Transacciones importadas correctamente'})
            
        except Exception as e:
            return JsonResponse({'success': False, 'message': f'Error al guardar las transacciones: {str(e)}'})
    
    return JsonResponse({'success': False, 'message': 'Método no permitido'})


@login_required
def get_categories(request):
    """Vista para obtener todas las categorías en formato JSON"""
    categories = Category.objects.all()
    categories_data = [{
        'id': category.id,
        'name': category.name,
        'type': category.type,
        'icon': category.icon if hasattr(category, 'icon') else None
    } for category in categories]
    
    return JsonResponse({'categories': categories_data})


@login_required
def get_accounts(request):
    """Vista para obtener todas las cuentas en formato JSON"""
    accounts = Account.objects.all()
    accounts_data = [{
        'id': account.id,
        'name': account.name,
        'balance': float(account.balance)
    } for account in accounts]
    
    return JsonResponse({'accounts': accounts_data})


@login_required
def import_excel(request):
    accounts = Account.objects.all()
    return render(request, 'finanzas/import_excel.html', {
        'accounts': accounts,
        'active_page': 'import',
    })


def create_auto_categories():
    """Crear categorías automáticamente basadas en conceptos bancarios comunes"""
    auto_categories = [
        # Gastos
        {'name': 'Supermercados', 'type': 'expense', 'keywords': ['supermercados', 'mercadona', 'carrefour', 'lidl', 'dia']},
        {'name': 'Transporte', 'type': 'expense', 'keywords': ['transporte', 'alquiler de vehiculos', 'gasolina', 'parking']},
        {'name': 'Compras Online', 'type': 'expense', 'keywords': ['compras a distancia', 'suscripciones', 'amazon', 'online']},
        {'name': 'Viajes', 'type': 'expense', 'keywords': ['agencias de viaje', 'hotel', 'vuelo', 'booking']},
        {'name': 'Restaurantes', 'type': 'expense', 'keywords': ['restaurantes', 'bares', 'comida']},
        {'name': 'Salud', 'type': 'expense', 'keywords': ['farmacia', 'medico', 'hospital', 'salud']},
        {'name': 'Entretenimiento', 'type': 'expense', 'keywords': ['cine', 'teatro', 'ocio', 'entretenimiento']},
        {'name': 'Servicios', 'type': 'expense', 'keywords': ['telefono', 'internet', 'luz', 'agua', 'gas']},
        
        # Ingresos
        {'name': 'Salario', 'type': 'income', 'keywords': ['nomina', 'salario', 'sueldo']},
        {'name': 'Transferencias Recibidas', 'type': 'income', 'keywords': ['transferencia recibida', 'ingreso']},
        
        # Transferencias
        {'name': 'Transferencias', 'type': 'transaccion', 'keywords': ['traspaso', 'transferencia']}
    ]
    
    created_categories = []
    for cat_data in auto_categories:
        category, created = Category.objects.get_or_create(
            name=cat_data['name'],
            type=cat_data['type']
        )
        if created:
            created_categories.append(category.name)
    
    return created_categories

def _normalize(text: str) -> str:
    t = unicodedata.normalize("NFKD", text or "")
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = t.lower()
    t = re.sub(r"[^a-z0-9\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()

def get_auto_category_for_concept(description: str, transaction_type: str = "expense"):
    """
    Devuelve (category_id, category_name) según transaction_type in {'expense','income','transfer'}
    """
    desc = _normalize(description)
    mappings = CATEGORY_KEYWORDS_BY_TYPE.get(transaction_type, CATEGORY_KEYWORDS_BY_TYPE["expense"])

    for cat_id, cat_name, keywords in mappings:
        for kw in keywords:
            if re.search(rf"\b{re.escape(kw)}\b", desc):
                return cat_id, cat_name

    return DEFAULT_CATEGORY_BY_TYPE.get(transaction_type, (42, "Sin categoría"))

@login_required
def process_excel(request):
    
    if request.method == 'POST' and request.FILES.get('excel_file'):
        try:
            import pandas as pd
            import re
            from datetime import datetime
            
            # Crear categorías automáticamente si no existen
            created_categories = create_auto_categories()
            
            # Obtener el archivo Excel
            excel_file = request.FILES['excel_file']
            
            # Leer el archivo Excel
            if excel_file.name.endswith('.xlsx'):
                df = pd.read_excel(excel_file, engine='openpyxl')
            else:
                df = pd.read_excel(excel_file, engine='xlrd')
            
            # Para este formato específico de banco, usar índices conocidos
            # Columna 1: F. Oper. (fecha operación)
            # Columna 2: F. Valor (fecha valor) 
            # Columna 4: Concepto
            # Columna 7: Importe
            # Columna 10: Saldo
            
            if len(df.columns) >= 8:  # Verificar que hay suficientes columnas
                date_col = df.columns[1]  # F. Oper.
                desc_col = df.columns[4]  # Concepto
                amount_col = df.columns[7]  # Importe
            else:
                # Fallback a detección automática si no hay suficientes columnas
                date_cols = []
                desc_cols = []
                amount_cols = []
                
                for col in df.columns:
                    col_str = str(col).lower()
                    if any(word in col_str for word in ['fecha', 'date', 'f. oper', 'f. valor', 'oper']):
                        date_cols.append(col)
                    if any(word in col_str for word in ['concepto', 'descripcion', 'description', 'detalle']):
                        desc_cols.append(col)
                    if any(word in col_str for word in ['importe', 'amount', 'saldo', 'valor', 'cantidad']) and 'fecha' not in col_str:
                        amount_cols.append(col)
                
                date_col = date_cols[0] if date_cols else df.columns[0]
                desc_col = desc_cols[0] if desc_cols else (df.columns[4] if len(df.columns) > 4 else df.columns[2] if len(df.columns) > 2 else df.columns[1])
                amount_col = amount_cols[0] if amount_cols else (df.columns[6] if len(df.columns) > 6 else df.columns[1] if len(df.columns) > 1 else df.columns[0])
            
            
            transactions = []
            incomes = []
            expenses = []
            transfers = []
            
            # Procesar cada fila del DataFrame
            for index, row in df.iterrows():
                try:
                    # Obtener fecha
                    date_val = row[date_col]
                    if pd.isna(date_val) or str(date_val).strip() == '' or 'oper' in str(date_val).lower():
                        continue
                    
                    # Saltar filas que parecen ser encabezados
                    fecha_val = str(date_val).strip() if not pd.isna(date_val) else ''
                    concepto_val = str(row[desc_col]).strip() if not pd.isna(row[desc_col]) else ''
                    
                    # Saltar si es fila de encabezado o vacía
                    if not fecha_val or fecha_val == 'nan' or \
                       'oper' in fecha_val.lower() or 'valor' in fecha_val.lower() or \
                       concepto_val.lower() in ['concepto', 'descripcion', 'descripción'] or \
                       fecha_val == 'F. Oper.' or concepto_val == 'Concepto':
                        continue
                    
                    # Convertir fecha a string en formato YYYY-MM-DD
                    if isinstance(date_val, str):
                        # Limpiar la fecha de caracteres extraños
                        fecha_clean = date_val.strip()
                        # Para formato DD/MM del banco
                        if '/' in fecha_clean and len(fecha_clean) <= 5:
                            # Formato DD/MM, agregar año actual
                            fecha = datetime.strptime(fecha_clean, '%d/%m')
                            fecha = fecha.replace(year=datetime.now().year)
                            date_obj = fecha
                        else:
                            # Intentar otros formatos
                            try:
                                date_obj = pd.to_datetime(date_val, dayfirst=True)
                            except:
                                date_obj = pd.to_datetime(date_val)
                    else:
                        date_obj = pd.to_datetime(date_val)
                    
                    date_str = date_obj.strftime('%Y-%m-%d')
                    
                    # Obtener descripción
                    description = str(row[desc_col]) if not pd.isna(row[desc_col]) else f'Transacción {index+1}'
                    
                    # Obtener importe
                    amount_val = row[amount_col]
                    if pd.isna(amount_val) or str(amount_val).strip() == '':
                        continue
                    
                    # Saltar si el valor parece ser un encabezado
                    if any(header_word in str(amount_val).lower() for header_word in ['importe', 'amount', 'saldo', 'valor', 'eur', 'divisa']):
                        continue
                    
                    # Limpiar y convertir importe
                    try:
                        if isinstance(amount_val, str):
                            # Remover caracteres no numéricos excepto punto, coma y signo menos
                            amount_clean = re.sub(r'[^\d.,-]', '', amount_val.strip())
                            amount_clean = amount_clean.replace(',', '.')
                            if not amount_clean or amount_clean in ['.', '-', '-.']:
                                continue
                            amount = float(amount_clean)
                        else:
                            amount = float(amount_val)
                        
                        if abs(amount) == 0:
                            continue

                    except (ValueError, TypeError):
                        continue
                    
                    # Clasificar transacción según el concepto
                    description_lower = description.lower()
                    
                    # Palabras clave para transferencias
                    transfer_keywords = ['traspaso', 'transferencia', 'transfer', 'envio', 'recibo', 'wallet', 'cuenta']
                    
                    # Determinar tipo de transacción
                    if any(keyword in description_lower for keyword in transfer_keywords):
                        transaction_type = 'transfer'
                    elif amount > 0:
                        transaction_type = 'income'
                    else:
                        transaction_type = 'expense'
                    
                    # Obtener categoría automática basada en el concepto
                    category_id, category_name = get_auto_category_for_concept(description, transaction_type)

                    
                    transaction = {
                        'date': date_str,
                        'description': description,
                        'amount': abs(amount),  # Usar valor absoluto
                        'type': transaction_type,
                        'original_amount': amount,  # Mantener el valor original para referencia
                        'category_id': category_id,
                        'category_name': category_name
                    }
                    
                    transactions.append(transaction)
                    
                    # Clasificar en las listas correspondientes
                    if transaction_type == 'transfer':
                        transfers.append(transaction)
                    elif transaction_type == 'income':
                        incomes.append(transaction)
                    else:
                        expenses.append(transaction)

                except Exception:
                    continue
            
            return JsonResponse({
                'success': True,
                'incomes': incomes,
                'expenses': expenses,
                'transfers': transfers,
                'transactions': transactions,
                'message': f'Excel procesado: {len(transactions)} transacciones ({len(incomes)} ingresos, {len(expenses)} gastos, {len(transfers)} transferencias).'
            })
            
        except Exception as e:
            return JsonResponse({'success': False, 'message': f'Error al procesar el archivo Excel: {str(e)}'})
    
    return JsonResponse({'success': False, 'message': 'No se proporcionó ningún archivo Excel'})

@login_required
def reports(request):
    from django.db.models import Count
    from collections import defaultdict
    import calendar
    import json
    
    # Obtener parámetros de filtro
    year = int(request.GET.get('year', datetime.now().year))
    month = request.GET.get('month', '')
    selected_month = int(month) if month else None
    
    # Datos básicos del mes actual
    current_month = datetime.now().month
    current_year = datetime.now().year
    
    # Determinar el período para los cálculos
    if selected_month:
        # Si se selecciona un mes específico
        filter_year = year
        filter_month = selected_month
        period_label = f"{calendar.month_name[selected_month]} {year}"
    else:
        # Si se selecciona todo el año, usar el mes actual para el resumen
        filter_year = current_year
        filter_month = current_month
        period_label = f"Mes actual ({calendar.month_name[current_month]} {current_year})"
    
    # 1. Resumen del período seleccionado
    if selected_month:
        # Datos del mes específico seleccionado
        monthly_income = Transaction.objects.filter(
            category__type='income',
            transaction_date__year=year,
            transaction_date__month=selected_month
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        monthly_expense = Transaction.objects.filter(
            category__type='expense',
            transaction_date__year=year,
            transaction_date__month=selected_month
        ).aggregate(total=Sum('amount'))['total'] or 0
    else:
        # Datos del mes actual
        monthly_income = Transaction.objects.filter(
            category__type='income',
            transaction_date__year=current_year,
            transaction_date__month=current_month
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        monthly_expense = Transaction.objects.filter(
            category__type='expense',
            transaction_date__year=current_year,
            transaction_date__month=current_month
        ).aggregate(total=Sum('amount'))['total'] or 0
    
    monthly_balance = monthly_income - monthly_expense
    
    # 2. Distribución de gastos por categorías (período seleccionado)
    if selected_month:
        expense_by_category_raw = Transaction.objects.filter(
            category__type='expense',
            transaction_date__year=year,
            transaction_date__month=selected_month
        ).values('category__name').annotate(
            total=Sum('amount')
        ).order_by('-total')
    else:
        expense_by_category_raw = Transaction.objects.filter(
            category__type='expense',
            transaction_date__year=current_year,
            transaction_date__month=current_month
        ).values('category__name').annotate(
            total=Sum('amount')
        ).order_by('-total')
    
    expense_by_category = [{
        'category__name': item['category__name'],
        'total': float(item['total']) if item['total'] else 0
    } for item in expense_by_category_raw]
    
    # 3. Evolución mensual del año actual
    monthly_evolution = []
    for m in range(1, 13):
        month_income = Transaction.objects.filter(
            category__type='income',
            transaction_date__year=year,
            transaction_date__month=m
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        month_expense = Transaction.objects.filter(
            category__type='expense',
            transaction_date__year=year,
            transaction_date__month=m
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        monthly_evolution.append({
            'month': calendar.month_name[m],
            'month_num': m,
            'income': float(month_income) if month_income else 0,
            'expense': float(month_expense) if month_expense else 0,
            'balance': float((month_income or 0) - (month_expense or 0))
        })
    
    # 4. Análisis de wallets/cuentas
    wallet_analysis = []
    accounts = Account.objects.all()
    for account in accounts:
        account_income = Transaction.objects.filter(
            account=account,
            category__type='income',
            transaction_date__year=current_year
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        account_expense = Transaction.objects.filter(
            account=account,
            category__type='expense',
            transaction_date__year=current_year
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        yearly_balance = float(account_income) - float(account_expense)
        wallet_analysis.append({
            'name': account.name,
            'balance': float(account.balance),
            'yearly_income': float(account_income),
            'yearly_expense': float(account_expense),
            'yearly_balance': yearly_balance,
            'type': account.category.type if account.category else 'N/A',
            'logo': account.logo
        })
    
    # 5. Top categorías de gastos (año actual)
    top_expense_categories_raw = Transaction.objects.filter(
        category__type='expense',
        transaction_date__year=current_year
    ).values('category__name').annotate(
        total=Sum('amount'),
        count=Count('id')
    ).order_by('-total')[:10]
    
    top_expense_categories = [{
        'category__name': item['category__name'],
        'total': float(item['total']) if item['total'] else 0,
        'count': item['count']
    } for item in top_expense_categories_raw]
    
    # 6. Evolución anual (últimos 3 años)
    yearly_evolution = []
    for y in range(current_year - 2, current_year + 1):
        year_income = Transaction.objects.filter(
            category__type='income',
            transaction_date__year=y
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        year_expense = Transaction.objects.filter(
            category__type='expense',
            transaction_date__year=y
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        yearly_evolution.append({
            'year': y,
            'income': float(year_income) if year_income else 0,
            'expense': float(year_expense) if year_expense else 0,
            'balance': float((year_income or 0) - (year_expense or 0))
        })
    
    # 7. Estadísticas adicionales
    total_transactions = Transaction.objects.count()
    avg_transaction = Transaction.objects.aggregate(avg=Sum('amount'))['avg'] or 0
    
    context = {
        'monthly_income': float(monthly_income) if monthly_income else 0,
        'monthly_expense': float(monthly_expense) if monthly_expense else 0,
        'monthly_balance': float(monthly_balance) if monthly_balance else 0,
        'expense_by_category': json.dumps(expense_by_category),
        'monthly_evolution': json.dumps(monthly_evolution),
        'wallet_analysis': wallet_analysis,
        'top_expense_categories': json.dumps(top_expense_categories),
        'yearly_evolution': json.dumps(yearly_evolution),
        'total_transactions': total_transactions,
        'avg_transaction': float(avg_transaction) if avg_transaction else 0,
        'current_year': current_year,
        'current_month': current_month,
        'selected_year': year,
        'selected_month': selected_month,
        'period_label': period_label,
        'years_range': range(current_year - 5, current_year + 1),
    }
    
    context['active_page'] = 'reports'
    return render(request, 'finanzas/reports.html', context)

@login_required
def investment_assets(request):
    """
    Vista para gestionar activos de inversión
    Muestra wallets de inversión y permite agregar valores de activos
    """
    # Obtener solo las cuentas con categorías crypto (ID: 3) e inversión (ID: 2)
    investment_accounts = Account.objects.filter(
        category_id__in=[2, 3]  # 2: Inversión, 3: Crypto
    ).order_by('name')
    
    # Obtener los últimos valores registrados para cada cuenta
    latest_values = {}
    for account in investment_accounts:
        latest_value = AssetValue.objects.filter(account=account).first()
        if latest_value:
            latest_values[account.id] = {
                'value': latest_value.value,
                'date': latest_value.date_recorded,
                'growth_percentage': latest_value.growth_percentage,
                'growth_amount': latest_value.growth_amount
            }
    
    context = {
        'investment_accounts': investment_accounts,
        'latest_values': latest_values,
    }
    
    context['active_page'] = 'investments'
    return render(request, 'finanzas/investment_assets.html', context)

@login_required
def add_asset_value(request):
    """
    Vista para agregar un nuevo valor de activo
    """
    if request.method == 'POST':
        account_id = request.POST.get('account_id')
        value = request.POST.get('value')
        date_recorded = request.POST.get('date_recorded')
        notes = request.POST.get('notes', '')
        
        try:
            account = Account.objects.get(id=account_id)
            
            # Crear o actualizar el valor del activo para esa fecha
            asset_value, created = AssetValue.objects.update_or_create(
                account=account,
                date_recorded=date_recorded,
                defaults={
                    'value': Decimal(value),
                    'notes': notes
                }
            )
            
            return JsonResponse({
                'success': True,
                'message': 'Valor de activo guardado correctamente',
                'created': created
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Error al guardar: {str(e)}'
            })
    
    return JsonResponse({'success': False, 'message': 'Método no permitido'})

@login_required
def asset_performance(request, account_id):
    """
    Vista para mostrar el rendimiento de un activo específico
    Genera gráficos de evolución y rentabilidad
    """
    account = get_object_or_404(Account, id=account_id)
    
    # Obtener todos los valores registrados para esta cuenta ordenados por fecha ascendente
    asset_values = AssetValue.objects.filter(account=account).order_by('date_recorded')
    
    if not asset_values.exists():
        context = {
            'account': account,
            'no_data': True
        }
        return render(request, 'finanzas/asset_performance.html', context)
    
    # Preparar datos para gráficos
    dates = []
    values = []
    growth_percentages = []
    
    first_value = asset_values.first().value
    
    for asset_value in asset_values:
        dates.append(asset_value.date_recorded.strftime('%Y-%m-%d'))
        values.append(float(asset_value.value))
        
        # Calcular rentabilidad acumulada desde el primer valor
        if first_value > 0:
            cumulative_growth = ((asset_value.value - first_value) / first_value) * 100
            growth_percentages.append(float(cumulative_growth))
        else:
            growth_percentages.append(0)
    
    # Calcular estadísticas
    current_value = asset_values.last().value  # El último valor registrado (más reciente)
    initial_value = asset_values.first().value  # El primer valor registrado (más antiguo)
    total_growth = current_value - initial_value if initial_value > 0 else 0
    total_growth_percentage = (total_growth / initial_value * 100) if initial_value > 0 else 0
    
    # Calcular rentabilidad promedio mensual
    if len(asset_values) > 1:
        days_diff = (asset_values.last().date_recorded - asset_values.first().date_recorded).days
        if days_diff > 0:
            monthly_avg_growth = (total_growth_percentage / days_diff) * 30
        else:
            monthly_avg_growth = 0
    else:
        monthly_avg_growth = 0
    
    context = {
        'account': account,
        'asset_values': asset_values,
        'dates': dates,
        'values': values,
        'growth_percentages': growth_percentages,
        'current_value': current_value,
        'initial_value': initial_value,
        'total_growth': total_growth,
        'total_growth_percentage': total_growth_percentage,
        'monthly_avg_growth': monthly_avg_growth,
        'no_data': False
    }
    
    return render(request, 'finanzas/asset_performance.html', context)


def register(request):
    """Vista para el registro de nuevos usuarios"""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Cuenta creada para {username}!')
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})