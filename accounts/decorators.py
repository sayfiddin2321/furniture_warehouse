from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps

def admin_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        # Agar foydalanuvchi login qilmagan bo'lsa
        if not request.user.is_authenticated:
            messages.error(request, "Iltimos, tizimga kiring!")
            return redirect('accounts:login')

        # Agar foydalanuvchi admin bo'lmasa
        if not request.user.is_administrator():
            messages.error(request, "Bu sahifaga kirish uchun admin huquqingiz yo'q!")
            return redirect('warehouses:list')

        # Agar hammasi to'g'ri bo'lsa view ga o'tkazadi
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def warehouse_keeper_required(view_func):
    @wraps(view_func)   
    def _wrapped_view(request, *args, **kwargs):
        # Agar foydalanuvchi login qilmagan bo'lsa
        if not request.user.is_authenticated:
            messages.error(request, "Iltimos, tizimga kiring!")
            return redirect('accounts:login')

        # Admin bo'lsa hammasiga ruxsat beriladi
        if request.user.is_administrator():
            return view_func(request, *args, **kwargs)

        # Agar foydalanuvchi warehouse keeper bo'lmasa
        if not request.user.is_warehouse_keeper():
            messages.error(request, "Bu sahifaga kirish uchun ruxsat yo'q!")
            return redirect('warehouses:list')

        # Agar hammasi to'g'ri bo'lsa view ga o'tkazadi
        return view_func(request, *args, **kwargs)
    return _wrapped_view
