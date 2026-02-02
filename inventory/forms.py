from django import forms
from .models import InventoryMovement
from products.models import Product
from warehouses.models import Warehouse

class IncomeForm(forms.ModelForm):
    class Meta:
        model = InventoryMovement
        fields = ['product', 'quantity', 'description']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user and not user.is_administrator():
            # Omborchi faqat o'z omboridagi mahsulotlarga kirim qilishi mumkin
            if user.warehouse:
                self.fields['product'].queryset = Product.objects.filter(
                    warehouse=user.warehouse, 
                    is_active=True
                )
            else:
                self.fields['product'].queryset = Product.objects.none()

class OutcomeForm(forms.ModelForm):
    class Meta:
        model = InventoryMovement
        fields = ['product', 'quantity', 'description']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user and not user.is_administrator():
            if user.warehouse:
                self.fields['product'].queryset = Product.objects.filter(
                    warehouse=user.warehouse, 
                    is_active=True
                )
            else:
                self.fields['product'].queryset = Product.objects.none()

class TransferForm(forms.ModelForm):
    class Meta:
        model = InventoryMovement
        fields = ['product', 'from_warehouse', 'to_warehouse', 'quantity', 'description']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-control'}),
            'from_warehouse': forms.Select(attrs={'class': 'form-control'}),
            'to_warehouse': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Faqat adminlar o'tkazma qilishi mumkin
        if user and not user.is_administrator():
            self.fields['product'].widget = forms.HiddenInput()
            self.fields['from_warehouse'].widget = forms.HiddenInput()
            self.fields['to_warehouse'].widget = forms.HiddenInput()

class AdjustmentForm(forms.ModelForm):
    class Meta:
        model = InventoryMovement
        fields = ['product', 'quantity', 'description']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user and not user.is_administrator():
            if user.warehouse:
                self.fields['product'].queryset = Product.objects.filter(
                    warehouse=user.warehouse, 
                    is_active=True
                )
            else:
                self.fields['product'].queryset = Product.objects.none()