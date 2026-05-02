from django.contrib import admin
from .models import Account, Category, Transaction, AccountTransfer, AssetValue

@admin.register(AssetValue)
class AssetValueAdmin(admin.ModelAdmin):
    list_display = ['account', 'value', 'date_recorded', 'growth_percentage', 'growth_amount', 'created_at']
    list_filter = ['account', 'date_recorded']
    search_fields = ['account__name', 'notes']
    ordering = ['-date_recorded']
    date_hierarchy = 'date_recorded'
    
    def growth_percentage(self, obj):
        growth = obj.growth_percentage
        if growth > 0:
            return f"+{growth:.2f}%"
        elif growth < 0:
            return f"{growth:.2f}%"
        return "0.00%"
    growth_percentage.short_description = 'Crecimiento %'
    
    def growth_amount(self, obj):
        growth = obj.growth_amount
        if growth > 0:
            return f"+{growth:.2f}€"
        elif growth < 0:
            return f"{growth:.2f}€"
        return "0.00€"
    growth_amount.short_description = 'Crecimiento €'

admin.site.register(Account)
admin.site.register(Category)
admin.site.register(Transaction)
admin.site.register(AccountTransfer)
