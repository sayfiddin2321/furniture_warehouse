from django.contrib import admin
from .models import Warehouse

@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ('name', 'address', 'responsible_person', 'phone', 'get_total_products', 'is_active')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'address', 'responsible_person')
    list_editable = ('is_active',)
    
    def get_total_products(self, obj):
        return obj.get_total_products()
    get_total_products.short_description = "Mahsulotlar soni"