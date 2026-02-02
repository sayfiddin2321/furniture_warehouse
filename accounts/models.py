from django.contrib.auth.models import AbstractUser
from django.db import models
from warehouses.models import Warehouse

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Administrator'),
        ('warehouse_keeper', 'Omborchi'),
    )
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='warehouse_keeper')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.SET_NULL, null=True, blank=True, related_name='keepers')
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Foydalanuvchi"
        verbose_name_plural = "Foydalanuvchilar"
    
    def __str__(self):
        return f"{self.username} - {self.get_role_display()}"
    
    def is_administrator(self):
        return self.role == 'admin'
    
    def is_warehouse_keeper(self):
        return self.role == 'warehouse_keeper'