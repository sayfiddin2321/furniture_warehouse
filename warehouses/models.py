from django.db import models

class Warehouse(models.Model):
    name = models.CharField(max_length=200, verbose_name="Ombor nomi")
    address = models.TextField(verbose_name="Manzili")
    responsible_person = models.CharField(max_length=100, verbose_name="Mas'ul shaxs")
    phone = models.CharField(max_length=20, verbose_name="Telefon", blank=True)
    email = models.EmailField(verbose_name="Email", blank=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan sana")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Yangilangan sana")
    is_active = models.BooleanField(default=True, verbose_name="Faol")
    
    class Meta:
        verbose_name = "Ombor"
        verbose_name_plural = "Omborlar"
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def get_total_products(self):
        return self.products.count()
    
    def get_total_value(self):
        total = 0
        for product in self.products.all():
            total += product.price * product.quantity
        return total