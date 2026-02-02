from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import models
from django.db.models import Q, Sum
from django.core.paginator import Paginator
from .models import Product
from .forms import ProductForm, ProductSearchForm
from warehouses.models import Warehouse
from accounts.decorators import admin_required, warehouse_keeper_required

@login_required
def product_list(request):
    # Foydalanuvchi roliga qarab mahsulotlarni filter qilish
    if request.user.is_administrator():
        products = Product.objects.filter(is_active=True)
    else:
        # Omborchi faqat o'z omboridagi mahsulotlarni ko'radi
        if request.user.warehouse:
            products = Product.objects.filter(warehouse=request.user.warehouse, is_active=True)
        else:
            products = Product.objects.none()
            messages.warning(request, "Sizga ombor biriktirilmagan!")
    
    # Qidiruv va filter
    search_form = ProductSearchForm(request.GET or None)
    if search_form.is_valid():
        query = Q()
        
        name = search_form.cleaned_data.get('name')
        category = search_form.cleaned_data.get('category')
        warehouse = search_form.cleaned_data.get('warehouse')
        min_price = search_form.cleaned_data.get('min_price')
        max_price = search_form.cleaned_data.get('max_price')
        material = search_form.cleaned_data.get('material')
        low_stock = search_form.cleaned_data.get('low_stock')
        
        if name:
            query &= Q(name__icontains=name)
        if category:
            query &= Q(category=category)
        if warehouse:
            query &= Q(warehouse=warehouse)
        if min_price:
            query &= Q(price__gte=min_price)
        if max_price:
            query &= Q(price__lte=max_price)
        if material:
            query &= Q(material=material)
        if low_stock:
            query &= Q(quantity__lte=models.F('min_quantity'))
        
        products = products.filter(query)
    
    # Pagination
    paginator = Paginator(products, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'products': page_obj,
        'search_form': search_form,
        'total_value': products.aggregate(Sum('price'))['price__sum'] or 0,
        'total_items': products.count(),
    }
    return render(request, 'products/product_list.html', context)

@login_required
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    
    # Ruxsat tekshirish
    if not request.user.is_administrator() and product.warehouse != request.user.warehouse:
        messages.error(request, "Bu mahsulotni ko'rish uchun ruxsatingiz yo'q!")
        return redirect('products:list')
    
    context = {
        'product': product,
        'movement_history': product.get_movement_history()[:10],
    }
    return render(request, 'products/product_detail.html', context)

@login_required
@admin_required
def product_create(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f"Mahsulot '{product.name}' yaratildi!")
            return redirect('products:detail', pk=product.pk)
    else:
        form = ProductForm()
    
    return render(request, 'products/product_create.html', {'form': form})

@login_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    
    # Ruxsat tekshirish
    if not request.user.is_administrator() and product.warehouse != request.user.warehouse:
        messages.error(request, "Bu mahsulotni tahrirlash uchun ruxsatingiz yo'q!")
        return redirect('products:list')
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            product = form.save()
            messages.success(request, f"Mahsulot '{product.name}' yangilandi!")
            return redirect('products:detail', pk=product.pk)
    else:
        form = ProductForm(instance=product)
    
    return render(request, 'products/product_edit.html', {'form': form, 'product': product})

@login_required
@admin_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        product.is_active = False
        product.save()
        messages.success(request, f"Mahsulot '{product.name}' o'chirildi!")
        return redirect('products:list')
    
    return render(request, 'products/product_delete.html', {'product': product})

@login_required
def low_stock_alert(request):
    if request.user.is_administrator():
        products = Product.objects.filter(is_active=True)
    else:
        if request.user.warehouse:
            products = Product.objects.filter(warehouse=request.user.warehouse, is_active=True)
        else:
            products = Product.objects.none()
    
    low_stock_products = products.filter(quantity__lte=models.F('min_quantity'))
    
    context = {
        'products': low_stock_products,
        'total_low_stock': low_stock_products.count(),
    }
    return render(request, 'products/low_stock.html', context)
