from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Category
from .forms import CategoryForm
from accounts.decorators import admin_required

@login_required
@admin_required
def category_list(request):
    categories = Category.objects.all()
    total_products_count = sum(category.get_products_count() for category in categories)
    return render(request, 'categories/list.html', {
        'categories': categories,
        'total_products_count': total_products_count
    })

@login_required
@admin_required
def category_create(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save()
            messages.success(request, f"Kategoriya '{category.name}' yaratildi!")
            return redirect('categories:list')
    else:
        form = CategoryForm()
    
    return render(request, 'categories/create.html', {'form': form})

@login_required
@admin_required
def category_edit(request, pk):
    category = get_object_or_404(Category, pk=pk)
    
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, f"Kategoriya '{category.name}' yangilandi!")
            return redirect('categories:list')
    else:
        form = CategoryForm(instance=category)
    
    return render(request, 'categories/edit.html', {'form': form, 'category': category})

@login_required
@admin_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    
    if request.method == 'POST':
        category.delete()
        messages.success(request, f"Kategoriya '{category.name}' o'chirildi!")
        return redirect('categories:list')
    
    return render(request, 'categories/delete.html', {'category': category})