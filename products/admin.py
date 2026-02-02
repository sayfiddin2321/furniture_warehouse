from django.contrib import admin
from .models import Product

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'warehouse', 'quantity', 'min_quantity', 'price', 'get_total_value', 'is_low_stock_display')
    list_filter = ('category', 'warehouse', 'material', 'is_active')
    search_fields = ('name', 'barcode', 'description')
    list_editable = ('quantity', 'min_quantity', 'price')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Asosiy ma\'lumotlar', {
            'fields': ('name', 'category', 'description', 'image')
        }),
        ('Texnik ma\'lumotlar', {
            'fields': ('material', 'color', 'barcode')
        }),
        ('Narx va miqdor', {
            'fields': ('price', 'quantity', 'min_quantity')
        }),
        ('Ombor', {
            'fields': ('warehouse',)
        }),
        ('Status', {
            'fields': ('is_active', 'created_at', 'updated_at')
        }),
    )
    
    def get_total_value(self, obj):
        return f"{obj.get_total_value():,.2f} so'm"
    get_total_value.short_description = "Jami qiymati"
    
    def is_low_stock_display(self, obj):
        if obj.is_low_stock():
            return "⚠️ Kam"
        return "✅ Normal"
    is_low_stock_display.short_description = "Qoldiq holati"