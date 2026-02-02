from django import forms
from .models import Product
from categories.models import Category
from warehouses.models import Warehouse

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'name', 'category', 'material', 'color', 
            'price', 'barcode', 'warehouse', 'quantity',
            'min_quantity', 'description', 'image'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'material': forms.Select(attrs={'class': 'form-control'}),
            'color': forms.TextInput(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'barcode': forms.TextInput(attrs={'class': 'form-control'}),
            'warehouse': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'min_quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }

class ProductSearchForm(forms.Form):
    name = forms.CharField(required=False, label='Nomi bo‘yicha')
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(), 
        required=False, 
        label='Kategoriya',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    warehouse = forms.ModelChoiceField(
        queryset=Warehouse.objects.filter(is_active=True), 
        required=False, 
        label='Ombor',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    min_price = forms.DecimalField(
        required=False, 
        label='Min narx',
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'})
    )
    max_price = forms.DecimalField(
        required=False, 
        label='Max narx',
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'})
    )
    material = forms.ChoiceField(
        choices=[('', '--- Barchasi ---')] + list(Product.MATERIAL_CHOICES),
        required=False,
        label='Material',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    low_stock = forms.BooleanField(
        required=False, 
        label='Kam qolgan mahsulotlar',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    def clean(self):
        cleaned_data = super().clean()
        min_price = cleaned_data.get('min_price')
        max_price = cleaned_data.get('max_price')
        
        if min_price and max_price and min_price > max_price:
            raise forms.ValidationError("Min narx Max narxdan katta bo'lishi mumkin emas.")
        
        return cleaned_data