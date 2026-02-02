from django.db import models
from django.contrib.auth import get_user_model
from products.models import Product
from warehouses.models import Warehouse

User = get_user_model()

class MovementType(models.TextChoices):
    INCOME = 'income', 'Kirim'
    OUTCOME = 'outcome', 'Chiqim'
    TRANSFER = 'transfer', 'O\'tkazma'
    ADJUSTMENT = 'adjustment', 'Tuzatish'

class InventoryMovement(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='movements', verbose_name="Mahsulot")
    movement_type = models.CharField(max_length=20, choices=MovementType.choices, verbose_name="Harakat turi")
    quantity = models.IntegerField(verbose_name="Miqdor")
    from_warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, 
                                      related_name='outgoing_movements', 
                                      verbose_name="Qayerdan",
                                      null=True, blank=True)
    to_warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, 
                                    related_name='incoming_movements', 
                                    verbose_name="Qayerga",
                                    null=True, blank=True)
    description = models.TextField(blank=True, verbose_name="Izoh")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='movements', verbose_name="Kim tomonidan")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Sana")
    reference_number = models.CharField(max_length=50, unique=True, verbose_name="Dokument raqami")
    
    class Meta:
        verbose_name = "Inventar harakati"
        verbose_name_plural = "Inventar harakatlari"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_movement_type_display()} - {self.product.name} ({self.quantity})"
    
    def save(self, *args, **kwargs):
        import uuid
        if not self.reference_number:
            self.reference_number = f"MOV-{uuid.uuid4().hex[:8].upper()}"
        
        # Miqdorni yangilash
        if self.movement_type == MovementType.INCOME:
            self.product.quantity += self.quantity
            self.product.save()
        elif self.movement_type == MovementType.OUTCOME:
            self.product.quantity -= self.quantity
            if self.product.quantity < 0:
                self.product.quantity = 0
            self.product.save()
        elif self.movement_type == MovementType.TRANSFER:
            if self.from_warehouse and self.to_warehouse:
                # Eskisidan chiqarish
                from_product = Product.objects.get(
                    pk=self.product.pk,
                    warehouse=self.from_warehouse
                )
                from_product.quantity -= self.quantity
                from_product.save()
                
                # Yangisiga qo'shish
                to_product, created = Product.objects.get_or_create(
                    name=self.product.name,
                    category=self.product.category,
                    material=self.product.material,
                    color=self.product.color,
                    price=self.product.price,
                    barcode=self.product.barcode,
                    warehouse=self.to_warehouse,
                    defaults={
                        'quantity': self.quantity,
                        'min_quantity': self.product.min_quantity,
                    }
                )
                if not created:
                    to_product.quantity += self.quantity
                    to_product.save()
        
        super().save(*args, **kwargs)