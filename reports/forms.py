from django import forms
from django.utils import timezone
from datetime import datetime
from products.models import Product
from warehouses.models import Warehouse

class DateRangeForm(forms.Form):
    start_date = forms.DateField(
        label='Boshlanish sanasi',
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'value': timezone.now().date().replace(day=1)
        })
    )
    end_date = forms.DateField(
        label='Tugash sanasi',
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'value': timezone.now().date()
        })
    )
    
    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        
        if start_date and end_date and start_date > end_date:
            raise forms.ValidationError("Boshlanish sanasi tugash sanasidan keyin bo'lishi mumkin emas!")
        
        return cleaned_data

class WarehouseReportForm(forms.Form):
    warehouse = forms.ModelChoiceField(
        queryset=Warehouse.objects.filter(is_active=True),
        required=False,
        label='Ombor',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    show_low_stock = forms.BooleanField(
        required=False,
        label='Kam qolgan mahsulotlarni ko\'rsatish',
        initial=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    show_zero_stock = forms.BooleanField(
        required=False,
        label='Tugagan mahsulotlarni ko\'rsatish',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )

class ProductMovementReportForm(forms.Form):
    product = forms.ModelChoiceField(
        queryset=Product.objects.filter(is_active=True),
        required=False,
        label='Mahsulot',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    period = forms.ChoiceField(
        choices=[
            ('today', 'Bugun'),
            ('week', 'So\'nggi 7 kun'),
            ('month', 'So\'nggi 30 kun'),
            ('custom', 'Maxsus davr'),
        ],
        initial='week',
        label='Davr',
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'})
    )
    
    start_date = forms.DateField(
        required=False,
        label='Boshlanish sanasi',
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    end_date = forms.DateField(
        required=False,
        label='Tugash sanasi',
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    def clean(self):
        cleaned_data = super().clean()
        period = cleaned_data.get('period')
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        
        if period == 'custom':
            if not start_date or not end_date:
                raise forms.ValidationError("Maxsus davr uchun ikkala sana ham kiritilishi kerak!")
            if start_date > end_date:
                raise forms.ValidationError("Boshlanish sanasi tugash sanasidan keyin bo'lishi mumkin emas!")
        
        return cleaned_data

class PDFReportForm(forms.Form):
    REPORT_TYPE_CHOICES = [
        ('daily', 'Kunlik hisobot'),
        ('weekly', 'Haftalik hisobot'),
        ('monthly', 'Oylik hisobot'),
        ('warehouse', 'Ombor hisoboti'),
        ('product', 'Mahsulot harakati'),
    ]
    
    report_type = forms.ChoiceField(
        choices=REPORT_TYPE_CHOICES,
        label='Hisobot turi',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    date = forms.DateField(
        label='Sana',
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'value': timezone.now().date()
        })
    )
    
    warehouse = forms.ModelChoiceField(
        queryset=Warehouse.objects.filter(is_active=True),
        required=False,
        label='Ombor',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    include_details = forms.BooleanField(
        required=False,
        label='Batafsil ma\'lumotlar',
        initial=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    include_charts = forms.BooleanField(
        required=False,
        label='Grafiklar',
        initial=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )