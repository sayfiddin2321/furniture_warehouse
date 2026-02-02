from django.db import models
from categories.models import Category
from warehouses.models import Warehouse
import uuid

class Product(models.Model):
    MATERIAL_CHOICES = (
        ('wood', 'Yog‘och'),
        ('metal', 'Metall'),
        ('plastic', 'Plastik'),
        ('glass', 'Shisha'),
        ('fabric', 'Mato'),
        ('leather', 'Charm'),
        ('composite', 'Kompozit'),
    )
    
    name = models.CharField(max_length=200, verbose_name="Mahsulot nomi")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products', verbose_name="Kategoriya")
    material = models.CharField(max_length=50, choices=MATERIAL_CHOICES, verbose_name="Material")
    color = models.CharField(max_length=50, verbose_name="Rang")
    price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Narx")
    barcode = models.CharField(max_length=50, verbose_name="Shtrix-kod")
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='products', verbose_name="Ombor")
    quantity = models.IntegerField(default=0, verbose_name="Miqdor")
    min_quantity = models.IntegerField(default=10, verbose_name="Minimal miqdor")
    description = models.TextField(blank=True, verbose_name="Tavsif")
    image = models.ImageField(upload_to='products/', blank=True, null=True, verbose_name="Rasm")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Qo'shilgan sana")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Yangilangan sana")
    is_active = models.BooleanField(default=True, verbose_name="Faol")
    
    class Meta:
        verbose_name = "Mebel mahsuloti"
        verbose_name_plural = "Mebel mahsulotlari"
        ordering = ['name']
        unique_together = ['barcode', 'warehouse']
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['barcode']),
            models.Index(fields=['warehouse']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.warehouse.name})"
    
    def save(self, *args, **kwargs):
        if not self.barcode:
            self.barcode = str(uuid.uuid4())[:13].replace('-', '').upper()
        super().save(*args, **kwargs)
    
    def get_total_value(self):
        return self.price * self.quantity
    
    def is_low_stock(self):
        return self.quantity <= self.min_quantity
    
    def get_movement_history(self):
        return self.movements.all()