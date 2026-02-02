from django.contrib.auth import login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import LoginForm, UserRegistrationForm
from .decorators import admin_required, warehouse_keeper_required

# Custom User modelni olish
User = get_user_model()

def login_view(request):
    if request.user.is_authenticated:
        return redirect('warehouses:list')
      
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Xush kelibsiz, {user.username}!")
            
            # Foydalanuvchi roliga qarab yo'naltirish
            if user.is_administrator():
                return redirect('warehouses:list')
            else:
                return redirect('inventory:dashboard')
    else:
        form = LoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "Siz tizimdan chiqdingiz!")
    return redirect('accounts:login')

@login_required
@admin_required
def user_list(request):
    users = User.objects.all()
    return render(request, 'accounts/user_list.html', {'users': users})


@login_required
@admin_required
def register_user(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            messages.success(request, f"Foydalanuvchi {user.username} muvaffaqiyatli yaratildi!")
            return redirect('accounts:user_list')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'accounts/register.html', {'form': form})
@login_required
@admin_required 
def deactivate_user(request, user_id):
    user = User.objects.get(id=user_id)
    if request.method == 'POST':
        user.is_active = False
        user.save()
        messages.success(request, f"Foydalanuvchi {user.username} muvaffaqiyatli deaktivatsiya qilindi!")
        return redirect('accounts:user_list')
    
    return render(request, 'accounts/deactivate_user.html', {'user': user})