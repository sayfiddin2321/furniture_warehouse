from django.db.models import Sum, Count, Q
from django.db import models
from datetime import datetime, timedelta
from inventory.models import InventoryMovement, MovementType
from products.models import Product
from warehouses.models import Warehouse

def get_daily_stats(date=None):
    """Kunlik statistikalar"""
    if not date:
        from django.utils import timezone
        date = timezone.now().date()
    
    movements = InventoryMovement.objects.filter(created_at__date=date)
    
    stats = {
        'date': date,
        'total_movements': movements.count(),
        'income': movements.filter(movement_type=MovementType.INCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0,
        'outcome': movements.filter(movement_type=MovementType.OUTCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0,
        'transfer': movements.filter(movement_type=MovementType.TRANSFER).aggregate(Sum('quantity'))['quantity__sum'] or 0,
        'income_count': movements.filter(movement_type=MovementType.INCOME).count(),
        'outcome_count': movements.filter(movement_type=MovementType.OUTCOME).count(),
        'transfer_count': movements.filter(movement_type=MovementType.TRANSFER).count(),
    }
    
    return stats

def get_monthly_stats(year=None, month=None):
    """Oylik statistikalar"""
    from django.utils import timezone
    now = timezone.now()
    
    if not year:
        year = now.year
    if not month:
        month = now.month
    
    movements = InventoryMovement.objects.filter(
        created_at__year=year,
        created_at__month=month
    )
    
    # Kunlik statistikalar
    daily_stats = {}
    for day in range(1, 32):
        day_movements = movements.filter(created_at__day=day)
        if day_movements.exists():
            daily_stats[day] = {
                'income': day_movements.filter(movement_type=MovementType.INCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0,
                'outcome': day_movements.filter(movement_type=MovementType.OUTCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0,
                'count': day_movements.count(),
            }
    
    stats = {
        'year': year,
        'month': month,
        'total_movements': movements.count(),
        'total_income': movements.filter(movement_type=MovementType.INCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0,
        'total_outcome': movements.filter(movement_type=MovementType.OUTCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0,
        'daily_stats': daily_stats,
        'warehouse_stats': get_warehouse_monthly_stats(year, month),
    }
    
    return stats

def get_warehouse_monthly_stats(year, month):
    """Omborlar bo'yicha oylik statistikalar"""
    warehouses = Warehouse.objects.filter(is_active=True)
    stats = []
    
    for warehouse in warehouses:
        movements = InventoryMovement.objects.filter(
            Q(from_warehouse=warehouse) | Q(to_warehouse=warehouse),
            created_at__year=year,
            created_at__month=month
        )
        
        stats.append({
            'warehouse': warehouse,
            'income': movements.filter(movement_type=MovementType.INCOME, to_warehouse=warehouse).aggregate(Sum('quantity'))['quantity__sum'] or 0,
            'outcome': movements.filter(movement_type=MovementType.OUTCOME, from_warehouse=warehouse).aggregate(Sum('quantity'))['quantity__sum'] or 0,
            'movement_count': movements.count(),
        })
    
    return stats

def get_low_stock_products():
    """Kam qolgan mahsulotlar"""
    products = Product.objects.filter(
        is_active=True,
        quantity__lte=models.F('min_quantity')
    ).order_by('quantity')
    
    return products

def get_top_products(limit=10):
    """Eng ko'p harakat qilingan mahsulotlar"""
    from django.db.models import Count
    
    top_products = Product.objects.annotate(
        movement_count=Count('movements')
    ).filter(
        movement_count__gt=0
    ).order_by('-movement_count')[:limit]
    
    return top_products