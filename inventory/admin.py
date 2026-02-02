from django.contrib import admin
from .models import InventoryMovement

@admin.register(InventoryMovement)
class InventoryMovementAdmin(admin.ModelAdmin):
    list_display = ('reference_number', 'product', 'get_movement_type_display', 'quantity', 'from_warehouse', 'to_warehouse', 'created_by', 'created_at')
    list_filter = ('movement_type', 'created_at', 'from_warehouse', 'to_warehouse')
    search_fields = ('reference_number', 'product__name', 'description')
    readonly_fields = ('reference_number', 'created_at', 'created_by')
    date_hierarchy = 'created_at'
    
    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)