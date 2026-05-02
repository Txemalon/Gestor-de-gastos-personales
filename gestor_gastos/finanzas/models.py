from django.db import models
from django.contrib.auth.models import User

class Category(models.Model):
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=20)  # 'ingreso' o 'gasto' o 'transaccion'

    def __str__(self):
        return self.name

class Account(models.Model):
    name = models.CharField(max_length=100)
    balance = models.DecimalField(max_digits=12, decimal_places=2)
    invested_capital = models.DecimalField(max_digits=12, decimal_places=2, default=0, help_text="Capital total invertido en esta cuenta (sin incluir ganancias)")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='accounts')
    logo = models.ImageField(upload_to='logos/', blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.balance} €)"
    
    @property
    def real_profit(self):
        """Calcula la ganancia real (balance actual - capital invertido)"""
        return self.balance - self.invested_capital
    
    @property
    def profit_percentage(self):
        """Calcula el porcentaje de ganancia real"""
        if self.invested_capital > 0:
            return (self.real_profit / self.invested_capital) * 100
        return 0

class Transaction(models.Model):
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='transactions')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='transactions')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_date = models.DateField()
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.amount} € en {self.account.name}"

class AccountTransfer(models.Model):
    from_account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='transfers_out')
    to_account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='transfers_in')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transfer_date = models.DateField()
    description = models.TextField(blank=True)

    def __str__(self):
        return f"Transferencia de {self.from_account.name} a {self.to_account.name} ({self.amount} €)"
    
    def save(self, *args, **kwargs):
        """
        Sobrescribe el método save para actualizar automáticamente el invested_capital
        cuando se transfiere dinero a una cuenta de inversión (categoría 'transaccion')
        """
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        # Si es una nueva transferencia y la cuenta destino es de inversión
        if is_new and self.to_account.category.type == 'transaccion':
            # Incrementar el capital invertido en la cuenta destino
            self.to_account.invested_capital += self.amount
            self.to_account.save()

class AssetValue(models.Model):
    """
    Modelo para registrar el valor de activos de inversión en el tiempo
    Permite hacer seguimiento de la rentabilidad de wallets como Binance, eToro, etc.
    """
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='asset_values')
    value = models.DecimalField(max_digits=12, decimal_places=2, help_text="Valor actual del activo en euros")
    date_recorded = models.DateField(help_text="Fecha en que se registró este valor")
    notes = models.TextField(blank=True, help_text="Notas adicionales sobre el valor (ej: precio BTC, distribución de activos)")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-date_recorded']
        unique_together = ['account', 'date_recorded']  # Un valor por cuenta por día
    
    def __str__(self):
        return f"{self.account.name}: {self.value}€ ({self.date_recorded})"
    
    @property
    def previous_value(self):
        """Obtiene el valor anterior registrado para calcular rentabilidad"""
        previous = AssetValue.objects.filter(
            account=self.account,
            date_recorded__lt=self.date_recorded
        ).first()
        return previous
    
    @property
    def growth_percentage(self):
        """Calcula el porcentaje de crecimiento respecto al capital invertido total"""
        if self.account.invested_capital > 0:
            return ((self.value - self.account.invested_capital) / self.account.invested_capital) * 100
        return 0
    
    @property
    def growth_amount(self):
        """Calcula la ganancia real en euros (valor actual - capital invertido)"""
        return self.value - self.account.invested_capital
    
    def save(self, *args, **kwargs):
        """
        Sobrescribe el método save para actualizar automáticamente el balance de la cuenta
        cuando se registra un nuevo valor de activo
        """
        # Guardar el valor del activo
        super().save(*args, **kwargs)
        
        # Actualizar el balance de la cuenta con el nuevo valor
        self.account.balance = self.value
        self.account.save()

class UserProfile(models.Model):
    """
    Modelo para el perfil de usuario con información personalizable
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    name = models.CharField(max_length=100, default='Usuario', help_text="Nombre a mostrar en el perfil")
    profession = models.CharField(max_length=100, default='Software engineer', help_text="Profesión o título")
    profile_image = models.ImageField(upload_to='profile_images/', blank=True, null=True, help_text="Imagen de perfil")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Perfil de {self.name}"
    
    @property
    def profile_image_url(self):
        """Retorna la URL de la imagen de perfil o una imagen por defecto"""
        if self.profile_image:
            return self.profile_image.url
        return '/static/images/default-avatar.svg'
