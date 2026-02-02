from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Warehouse
from .forms import WarehouseForm
from accounts.decorators import admin_required

@login_required
@admin_required
def warehouse_list(request):
    warehouses = Warehouse.objects.filter(is_active=True)
    return render(request, 'warehouses/list.html', {'warehouses': warehouses})

@login_required
@admin_required
def warehouse_detail(request, pk):
    warehouse = get_object_or_404(Warehouse, pk=pk)
    products = warehouse.products.all()
    
    context = {
        'warehouse': warehouse,
        'products': products,
        'total_value': warehouse.get_total_value(),
    }
    return render(request, 'warehouses/detail.html', context)

@login_required
@admin_required
def warehouse_create(request):
    if request.method == 'POST':
        form = WarehouseForm(request.POST)
        if form.is_valid():
            warehouse = form.save()
            messages.success(request, f"Ombor '{warehouse.name}' muvaffaqiyatli yaratildi!")
            return redirect('warehouses:list')
    else:
        form = WarehouseForm()
    
    return render(request, 'warehouses/create.html', {'form': form})

@login_required
@admin_required
def warehouse_edit(request, pk):
    warehouse = get_object_or_404(Warehouse, pk=pk)
    
    if request.method == 'POST':
        form = WarehouseForm(request.POST, instance=warehouse)
        if form.is_valid():
            form.save()
            messages.success(request, f"Ombor '{warehouse.name}' muvaffaqiyatli yangilandi!")
            return redirect('warehouses:list')
    else:
        form = WarehouseForm(instance=warehouse)
    
    return render(request, 'warehouses/edit.html', {'form': form, 'warehouse': warehouse})

@login_required
@admin_required
def warehouse_delete(request, pk):
    warehouse = get_object_or_404(Warehouse, pk=pk)
    
    if request.method == 'POST':
        warehouse.is_active = False
        warehouse.save()
        messages.success(request, f"Ombor '{warehouse.name}' muvaffaqiyatli o'chirildi!")
        return redirect('warehouses:list')
    
    return render(request, 'warehouses/delete.html', {'warehouse': warehouse})