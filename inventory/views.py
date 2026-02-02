from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum, Count
from django.utils import timezone
from datetime import timedelta
from .models import InventoryMovement, MovementType
from .forms import IncomeForm, OutcomeForm, TransferForm, AdjustmentForm
from products.models import Product
from accounts.decorators import admin_required, warehouse_keeper_required

@login_required
def movement_list(request):
    movements = InventoryMovement.objects.all()
    
    # Filtrlar
    movement_type = request.GET.get('type')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    product_id = request.GET.get('product')
    
    if movement_type:
        movements = movements.filter(movement_type=movement_type)
    if start_date:
        movements = movements.filter(created_at__date__gte=start_date)
    if end_date:
        movements = movements.filter(created_at__date__lte=end_date)
    if product_id:
        movements = movements.filter(product_id=product_id)
    
    # Omborchi faqat o'z omboridagi harakatlarni ko'radi
    if not request.user.is_administrator():
        if request.user.warehouse:
            movements = movements.filter(
                Q(from_warehouse=request.user.warehouse) | 
                Q(to_warehouse=request.user.warehouse) |
                Q(product__warehouse=request.user.warehouse)
            )
    
    context = {
        'movements': movements.order_by('-created_at')[:50],
        'movement_types': MovementType.choices,
    }
    return render(request, 'inventory/movement_list.html', context)

@login_required
def income_create(request):
    if request.method == 'POST':
        form = IncomeForm(request.POST, user=request.user)
        if form.is_valid():
            movement = form.save(commit=False)
            movement.created_by = request.user
            movement.movement_type = MovementType.INCOME
            movement.save()
            
            messages.success(request, f"Kirim qayd etildi: {movement.product.name} ({movement.quantity} dona)")
            return redirect('inventory:movement_list')
    else:
        form = IncomeForm(user=request.user)
    
    return render(request, 'inventory/income_create.html', {'form': form})

@login_required
def outcome_create(request):
    if request.method == 'POST':
        form = OutcomeForm(request.POST, user=request.user)
        if form.is_valid():
            movement = form.save(commit=False)
            movement.created_by = request.user
            movement.movement_type = MovementType.OUTCOME
            
            # Omborda yetarli mahsulot borligini tekshirish
            if movement.product.quantity < movement.quantity:
                messages.error(request, f"Omborda yetarli mahsulot yo'q! Mavjud: {movement.product.quantity}")
                return render(request, 'inventory/outcome_create.html', {'form': form})
            
            movement.save()
            messages.success(request, f"Chiqim qayd etildi: {movement.product.name} ({movement.quantity} dona)")
            return redirect('inventory:movement_list')
    else:
        form = OutcomeForm(user=request.user)
    
    return render(request, 'inventory/outcome_create.html', {'form': form})

@login_required
@admin_required
def transfer_create(request):
    if request.method == 'POST':
        form = TransferForm(request.POST, user=request.user)
        if form.is_valid():
            movement = form.save(commit=False)
            movement.created_by = request.user
            movement.movement_type = MovementType.TRANSFER
            
            # Boshlang'ich omborda yetarli mahsulot borligini tekshirish
            product_in_from = Product.objects.filter(
                name=movement.product.name,
                warehouse=movement.from_warehouse
            ).first()
            
            if not product_in_from or product_in_from.quantity < movement.quantity:
                messages.error(request, f"Boshlang'ich omborda yetarli mahsulot yo'q!")
                return render(request, 'inventory/transfer_create.html', {'form': form})
            
            movement.save()
            messages.success(request, f"O'tkazma qayd etildi: {movement.quantity} dona")
            return redirect('inventory:movement_list')
    else:
        form = TransferForm(user=request.user)
    
    return render(request, 'inventory/transfer_create.html', {'form': form})

@login_required
def adjustment_create(request):
    if request.method == 'POST':
        form = AdjustmentForm(request.POST, user=request.user)
        if form.is_valid():
            movement = form.save(commit=False)
            movement.created_by = request.user
            movement.movement_type = MovementType.ADJUSTMENT
            
            # Mahsulot miqdorini yangilash
            movement.product.quantity = movement.quantity
            movement.product.save()
            
            movement.save()
            messages.success(request, f"Tuzatish qayd etildi: {movement.product.name}")
            return redirect('inventory:movement_list')
    else:
        form = AdjustmentForm(user=request.user)
    
    return render(request, 'inventory/adjustment_create.html', {'form': form})

@login_required
def movement_detail(request, pk):
    movement = get_object_or_404(InventoryMovement, pk=pk)
    
    # Ruxsat tekshirish
    if not request.user.is_administrator():
        if movement.from_warehouse != request.user.warehouse and movement.to_warehouse != request.user.warehouse:
            messages.error(request, "Bu harakatni ko'rish uchun ruxsatingiz yo'q!")
            return redirect('inventory:movement_list')
    
    return render(request, 'inventory/movement_detail.html', {'movement': movement})

@login_required
def dashboard_view(request):
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)
    
    # Harakatlar statistikasi
    if request.user.is_administrator():
        movements = InventoryMovement.objects.filter(created_at__date__gte=week_ago)
    else:
        if request.user.warehouse:
            movements = InventoryMovement.objects.filter(
                Q(from_warehouse=request.user.warehouse) | 
                Q(to_warehouse=request.user.warehouse) |
                Q(product__warehouse=request.user.warehouse),
                created_at__date__gte=week_ago
            )
        else:
            movements = InventoryMovement.objects.none()
    
    # Statistik ma'lumotlar
    income_total = movements.filter(movement_type=MovementType.INCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0
    outcome_total = movements.filter(movement_type=MovementType.OUTCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0
    transfer_total = movements.filter(movement_type=MovementType.TRANSFER).aggregate(Sum('quantity'))['quantity__sum'] or 0
    
    context = {
        'income_total': income_total,
        'outcome_total': outcome_total,
        'transfer_total': transfer_total,
        'movement_count': movements.count(),
        'recent_movements': movements.order_by('-created_at')[:10],
    }
    return render(request, 'inventory/dashboard.html', context)