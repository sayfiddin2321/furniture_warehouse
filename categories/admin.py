from django.contrib import admin
from .models import Category

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'get_products_count', 'created_at')
    search_fields = ('name', 'description')
    
    def get_products_count(self, obj):
        return obj.get_products_count()
    get_products_count.short_description = "Mahsulotlar soni"