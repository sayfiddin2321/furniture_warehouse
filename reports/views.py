from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.db import models
from django.db.models import Sum, Count, Q
from django.shortcuts import render
from django.utils import timezone
from datetime import datetime, timedelta, date
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from io import BytesIO
from products.models import Product
from products.forms import ProductSearchForm
from warehouses.models import Warehouse
from categories.models import Category
from inventory.models import InventoryMovement, MovementType
from accounts.decorators import admin_required
from django.shortcuts import render, get_object_or_404


@login_required
@admin_required
def daily_report(request):
    today = timezone.now().date()
    
    # Kunlik harakatlar
    movements = InventoryMovement.objects.filter(created_at__date=today)
    
    # Kunlik statistikalar
    warehouse_stats = []
    warehouses = Warehouse.objects.filter(is_active=True)
    
    for warehouse in warehouses:
        income = movements.filter(
            movement_type=MovementType.INCOME,
            to_warehouse=warehouse
        ).aggregate(Sum('quantity'))['quantity__sum'] or 0
        
        outcome = movements.filter(
            movement_type=MovementType.OUTCOME,
            from_warehouse=warehouse
        ).aggregate(Sum('quantity'))['quantity__sum'] or 0
        
        warehouse_stats.append({
            'warehouse': warehouse,
            'income': income,
            'outcome': outcome,
            'balance': income - outcome,
        })
    
    context = {
        'date': today,
        'movements': movements.order_by('-created_at'),
        'warehouse_stats': warehouse_stats,
        'total_income': movements.filter(movement_type=MovementType.INCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0,
        'total_outcome': movements.filter(movement_type=MovementType.OUTCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0,
    }
    
    return render(request, 'reports/daily_report.html', context)

@login_required
@admin_required
def monthly_report(request):
    # Oylik hisobot
    today = timezone.now().date()
    first_day = today.replace(day=1)
    
    # Oylik harakatlar
    movements = InventoryMovement.objects.filter(
        created_at__date__gte=first_day,
        created_at__date__lte=today
    )
    
    # Barcha mahsulotlar va ularning oylik harakatlari
    all_products = []
    products = Product.objects.filter(is_active=True)
    
    for product in products:
        monthly_income = movements.filter(
            product=product,
            movement_type=MovementType.INCOME
        ).aggregate(Sum('quantity'))['quantity__sum'] or 0
        
        monthly_outcome = movements.filter(
            product=product,
            movement_type=MovementType.OUTCOME
        ).aggregate(Sum('quantity'))['quantity__sum'] or 0
        
        # Boshlang'ich miqdorni hisoblash (oy boshidagi miqdor)
        initial_quantity = product.quantity - monthly_income + monthly_outcome
        
        all_products.append({
            'id': product.id,
            'name': product.name,
            'category': product.category,
            'warehouse': product.warehouse,
            'barcode': product.barcode,
            'initial_quantity': initial_quantity,
            'monthly_income': monthly_income,
            'monthly_outcome': monthly_outcome,
            'quantity': product.quantity,
            'min_quantity': product.min_quantity,
            'price': product.price,
            'get_total_value': product.get_total_value(),
        })
    
    # Kategoriyalar bo'yicha statistikalar
    category_stats = []
    products = Product.objects.filter(is_active=True)
    
    # Omborlar bo'yicha qoldiqlar
    warehouse_inventory = []
    for warehouse in Warehouse.objects.filter(is_active=True):
        warehouse_products = products.filter(warehouse=warehouse)
        total_value = sum(p.get_total_value() for p in warehouse_products)
        
        warehouse_inventory.append({
            'warehouse': warehouse,
            'product_count': warehouse_products.count(),
            'total_quantity': warehouse_products.aggregate(Sum('quantity'))['quantity__sum'] or 0,
            'total_value': total_value,
            'low_stock': warehouse_products.filter(quantity__lte=models.F('min_quantity')).count(),
        })
    
    context = {
        'month': first_day.strftime('%B %Y'),
        'movements': movements.count(),
        'all_products': all_products,
        'warehouse_inventory': warehouse_inventory,
        'total_inventory_value': sum(item['total_value'] for item in warehouse_inventory),
        'low_stock_total': sum(item['low_stock'] for item in warehouse_inventory),
        'total_quantity_sum': sum(item['total_quantity'] for item in warehouse_inventory),
    }
    
    return render(request, 'reports/monthly_report.html', context)

@login_required
@admin_required
def weekly_report(request):
    # Haftalik hisobot
    today = timezone.now().date()
    
    # Joriy haftaning boshini topish (dushanba)
    days_since_monday = today.weekday()  # 0 = Monday, 6 = Sunday
    week_start = today - timedelta(days=days_since_monday)
    week_end = week_start + timedelta(days=6)
    
    # Haftalik harakatlar
    movements = InventoryMovement.objects.filter(
        created_at__date__gte=week_start,
        created_at__date__lte=week_end
    )
    
    # Kunlik statistikalar
    daily_stats = []
    for i in range(7):
        day = week_start + timedelta(days=i)
        day_movements = movements.filter(created_at__date=day)
        
        income = day_movements.filter(movement_type=MovementType.INCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0
        outcome = day_movements.filter(movement_type=MovementType.OUTCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0
        
        daily_stats.append({
            'date': day,
            'movements_count': day_movements.count(),
            'income': income,
            'outcome': outcome,
            'balance': income - outcome,
        })
    
    # Mahsulotlar bo'yicha haftalik harakatlar
    product_weekly_stats = movements.values('product__name').annotate(
        total_quantity=Sum('quantity'),
        movements_count=Count('id')
    ).order_by('-total_quantity')[:20]  # Top 20 products
    
    # Omborlar bo'yicha statistikalar
    warehouse_weekly_stats = []
    for warehouse in Warehouse.objects.filter(is_active=True):
        warehouse_movements = movements.filter(
            Q(from_warehouse=warehouse) | Q(to_warehouse=warehouse)
        )
        
        income = warehouse_movements.filter(movement_type=MovementType.INCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0
        outcome = warehouse_movements.filter(movement_type=MovementType.OUTCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0
        
        warehouse_weekly_stats.append({
            'warehouse': warehouse,
            'movements_count': warehouse_movements.count(),
            'income': income,
            'outcome': outcome,
            'balance': income - outcome,
        })
    
    context = {
        'week_start': week_start,
        'week_end': week_end,
        'week_range': f"{week_start.strftime('%d.%m')} - {week_end.strftime('%d.%m.%Y')}",
        'movements': movements,
        'daily_stats': daily_stats,
        'product_weekly_stats': product_weekly_stats,
        'warehouse_weekly_stats': warehouse_weekly_stats,
        'total_income': movements.filter(movement_type=MovementType.INCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0,
        'total_outcome': movements.filter(movement_type=MovementType.OUTCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0,
        'total_balance': (movements.filter(movement_type=MovementType.INCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0) - (movements.filter(movement_type=MovementType.OUTCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0),
        'total_movements': movements.count(),
    }
    
    return render(request, 'reports/weekly_report.html', context)

@login_required
@admin_required
def yearly_report(request):
    # Yillik hisobot
    today = timezone.now().date()
    current_year = today.year
    year_start = date(current_year, 1, 1)
    year_end = date(current_year, 12, 31)
    
    # Yillik harakatlar
    movements = InventoryMovement.objects.filter(
        created_at__date__gte=year_start,
        created_at__date__lte=year_end
    )
    
    # Oylik statistikalar
    monthly_stats = []
    for month in range(1, 13):
        month_start = date(current_year, month, 1)
        if month == 12:
            month_end = date(current_year, 12, 31)
        else:
            month_end = date(current_year, month + 1, 1) - timedelta(days=1)
        
        month_movements = movements.filter(
            created_at__date__gte=month_start,
            created_at__date__lte=month_end
        )
        
        monthly_stats.append({
            'month': month,
            'month_name': month_start.strftime('%B'),
            'movements_count': month_movements.count(),
            'income': month_movements.filter(movement_type=MovementType.INCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0,
            'outcome': month_movements.filter(movement_type=MovementType.OUTCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0,
        })
    
    # Yillik mahsulot statistikasi
    yearly_product_stats = movements.values('product__name').annotate(
        total_quantity=Sum('quantity'),
        movements_count=Count('id')
    ).order_by('-total_quantity')[:50]  # Top 50 products
    
    # Yillik kategoriya statistikasi
    yearly_category_stats = movements.values('product__category__name').annotate(
        total_quantity=Sum('quantity'),
        movements_count=Count('id'),
        products_count=Count('product', distinct=True)
    ).order_by('-total_quantity')
    
    # Yillik ombor statistikasi
    yearly_warehouse_stats = []
    for warehouse in Warehouse.objects.filter(is_active=True):
        warehouse_movements = movements.filter(
            Q(from_warehouse=warehouse) | Q(to_warehouse=warehouse)
        )
        
        yearly_warehouse_stats.append({
            'warehouse': warehouse,
            'movements_count': warehouse_movements.count(),
            'income': warehouse_movements.filter(movement_type=MovementType.INCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0,
            'outcome': warehouse_movements.filter(movement_type=MovementType.OUTCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0,
            'products_count': Product.objects.filter(warehouse=warehouse, is_active=True).count(),
        })
    
    # Yillik umumiy statistikalar
    yearly_totals = {
        'total_movements': movements.count(),
        'total_income': movements.filter(movement_type=MovementType.INCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0,
        'total_outcome': movements.filter(movement_type=MovementType.OUTCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0,
        'total_products': Product.objects.filter(is_active=True).count(),
        'total_warehouses': Warehouse.objects.filter(is_active=True).count(),
        'total_categories': Category.objects.all().count(),
        'low_stock_products': Product.objects.filter(quantity__lte=models.F('min_quantity'), is_active=True).count(),
    }
    
    context = {
        'year': current_year,
        'year_range': f"01.01.{current_year} - 31.12.{current_year}",
        'movements': movements,
        'monthly_stats': monthly_stats,
        'yearly_product_stats': yearly_product_stats,
        'yearly_category_stats': yearly_category_stats,
        'yearly_warehouse_stats': yearly_warehouse_stats,
        'yearly_totals': yearly_totals,
    }
    
    return render(request, 'reports/yearly_report.html', context)

@login_required
@admin_required
def warehouse_report(request, warehouse_id=None):
    if warehouse_id:
        warehouse = get_object_or_404(Warehouse, pk=warehouse_id)
        products = Product.objects.filter(warehouse=warehouse, is_active=True)
    else:
        warehouse = None
        products = Product.objects.filter(is_active=True)
    
    # Qidiruv va filter
    search_form = ProductSearchForm(request.GET or None)
    if search_form.is_valid():
        query = Q()
        
        name = search_form.cleaned_data.get('name')
        category = search_form.cleaned_data.get('category')
        min_price = search_form.cleaned_data.get('min_price')
        max_price = search_form.cleaned_data.get('max_price')
        material = search_form.cleaned_data.get('material')
        low_stock = search_form.cleaned_data.get('low_stock')
        
        if name:
            query &= Q(name__icontains=name)
        if category:
            query &= Q(category=category)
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
    
    # Agar warehouse_id berilgan bo'lsa, faqat o'sha ombordagi mahsulotlarni ko'rsatish
    if warehouse_id:
        movements = InventoryMovement.objects.filter(
            Q(from_warehouse=warehouse) | Q(to_warehouse=warehouse)
        )[:50]
    else:
        movements = InventoryMovement.objects.all()[:50]
    
    # Statistik ma'lumotlar
    low_stock_count = products.filter(quantity__lte=models.F('min_quantity')).count()
    total_value = sum(p.get_total_value() for p in products)
    
    context = {
        'warehouse': warehouse,
        'products': page_obj,
        'movements': movements,
        'search_form': search_form,
        'total_products': products.count(),
        'total_quantity': products.aggregate(Sum('quantity'))['quantity__sum'] or 0,
        'total_value': total_value,
        'low_stock': low_stock_count,
    }
    
    return render(request, 'reports/warehouse_report.html', context)

@login_required
@admin_required
def product_movement_report(request):
    # Mahsulot harakati statistikasi
    product_id = request.GET.get('product')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    movements = InventoryMovement.objects.all()
    
    if product_id:
        movements = movements.filter(product_id=product_id)
    if start_date:
        movements = movements.filter(created_at__date__gte=start_date)
    if end_date:
        movements = movements.filter(created_at__date__lte=end_date)
    
    # Harakatlar bo'yicha guruhlash
    movement_stats = movements.values(
        'product__name',
        'movement_type'
    ).annotate(
        total_quantity=Sum('quantity'),
        count=Count('id')
    ).order_by('product__name')
    
    context = {
        'movement_stats': movement_stats,
        'total_movements': movements.count(),
        'total_quantity_sum': movement_stats.aggregate(total=Sum('total_quantity'))['total'] or 0,
        'products': Product.objects.filter(is_active=True),
    }
    
    return render(request, 'reports/product_movement_report.html', context)

@login_required
@admin_required
def generate_pdf_report(request, report_type):
    # PDF hisobot yaratish
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    
    # Sarlavha
    p.setFont("Helvetica-Bold", 16)
    p.drawString(1*inch, height - 1*inch, f"Mebel Ombori Hisobotlari")
    p.setFont("Helvetica", 12)
    p.drawString(1*inch, height - 1.5*inch, f"Hisobot turi: {report_type}")
    p.drawString(1*inch, height - 1.8*inch, f"Sana: {timezone.now().strftime('%Y-%m-%d %H:%M')}")
    
    # Ma'lumotlarni yozish
    p.setFont("Helvetica", 10)
    y_position = height - 2.5*inch
    
    if report_type == 'daily':
        # Kunlik hisobot ma'lumotlari
        today = timezone.now().date()
        movements = InventoryMovement.objects.filter(created_at__date=today)
        
        p.drawString(1*inch, y_position, f"Kun: {today}")
        y_position -= 0.3*inch
        p.drawString(1*inch, y_position, f"Jami harakatlar: {movements.count()}")
        y_position -= 0.4*inch
        
        # Harakatlar tafsilotlari
        p.setFont("Helvetica-Bold", 10)
        p.drawString(1*inch, y_position, "Kunlik harakatlar:")
        y_position -= 0.3*inch
        
        p.setFont("Helvetica", 8)
        for movement in movements.order_by('-created_at')[:20]:  # Oxirgi 20 harakat
            if y_position < 1*inch:
                p.showPage()
                p.setFont("Helvetica", 8)
                y_position = height - 1*inch
            
            movement_type = {
                'income': 'Kirim',
                'outcome': 'Chiqim', 
                'transfer': 'O\'tkazma',
                'adjustment': 'Tuzatish'
            }.get(movement.movement_type, movement.movement_type)
            
            p.drawString(1.2*inch, y_position, f"{movement.created_at.strftime('%H:%M')} - {movement.product.name} ({movement.quantity}) - {movement_type}")
            y_position -= 0.2*inch
        
    elif report_type == 'monthly':
        # Oylik hisobot
        today = timezone.now().date()
        first_day = today.replace(day=1)
        movements = InventoryMovement.objects.filter(
            created_at__date__gte=first_day,
            created_at__date__lte=today
        )
        
        p.drawString(1*inch, y_position, f"Oy: {first_day.strftime('%B %Y')}")
        y_position -= 0.3*inch
        p.drawString(1*inch, y_position, f"Jami harakatlar: {movements.count()}")
        y_position -= 0.4*inch
        
        # Omborlar va mahsulotlar
        p.setFont("Helvetica-Bold", 10)
        p.drawString(1*inch, y_position, "Omborlar bo'yicha mahsulotlar:")
        y_position -= 0.3*inch
        
        p.setFont("Helvetica", 8)
        for warehouse in Warehouse.objects.filter(is_active=True):
            if y_position < 1*inch:
                p.showPage()
                p.setFont("Helvetica", 8)
                y_position = height - 1*inch
            
            warehouse_products = Product.objects.filter(warehouse=warehouse, is_active=True)
            total_value = sum(p.get_total_value() for p in warehouse_products)
            
            p.drawString(1*inch, y_position, f"{warehouse.name}: {warehouse_products.count()} mahsulot, {warehouse_products.aggregate(Sum('quantity'))['quantity__sum'] or 0} dona, {total_value:,.0f} so'm")
            y_position -= 0.2*inch
            
            # Mahsulotlar ro'yxati
            for product in warehouse_products[:5]:  # Har ombordan 5 tagacha mahsulot
                if y_position < 1*inch:
                    p.showPage()
                    p.setFont("Helvetica", 8)
                    y_position = height - 1*inch
                
                p.drawString(1.5*inch, y_position, f"- {product.name}: {product.quantity} dona, {product.get_total_value():,.0f} so'm")
                y_position -= 0.15*inch
    
    elif report_type == 'warehouse':
        # Ombor hisoboti
        products = Product.objects.filter(is_active=True)
        total_value = sum(p.get_total_value() for p in products)
        
        p.drawString(1*inch, y_position, f"Jami mahsulotlar: {products.count()}")
        y_position -= 0.3*inch
        p.drawString(1*inch, y_position, f"Jami qiymat: {total_value:,.0f} so'm")
        y_position -= 0.4*inch
        
        # Mahsulotlar ro'yxati
        p.setFont("Helvetica-Bold", 10)
        p.drawString(1*inch, y_position, "Mahsulotlar:")
        y_position -= 0.3*inch
        
        p.setFont("Helvetica", 8)
        for product in products.order_by('name')[:30]:  # Birinchi 30 mahsulot
            if y_position < 1*inch:
                p.showPage()
                p.setFont("Helvetica", 8)
                y_position = height - 1*inch
            
            status = "Yetarli"
            if product.quantity <= 0:
                status = "Tugagan"
            elif product.quantity <= product.min_quantity:
                status = "Kam"
            
            p.drawString(1.2*inch, y_position, f"{product.name}: {product.quantity} dona ({status}) - {product.get_total_value():,.0f} so'm")
            y_position -= 0.2*inch
    
    elif report_type == 'weekly':
        # Haftalik hisobot
        today = timezone.now().date()
        days_since_monday = today.weekday()  # 0 = Monday, 6 = Sunday
        week_start = today - timedelta(days=days_since_monday)
        week_end = week_start + timedelta(days=6)
        
        movements = InventoryMovement.objects.filter(
            created_at__date__gte=week_start,
            created_at__date__lte=week_end
        )
        
        p.drawString(1*inch, y_position, f"Hafta: {week_start.strftime('%d.%m')} - {week_end.strftime('%d.%m.%Y')}")
        y_position -= 0.3*inch
        p.drawString(1*inch, y_position, f"Jami harakatlar: {movements.count()}")
        y_position -= 0.4*inch
        
        # Kunlik statistikalar
        p.setFont("Helvetica-Bold", 10)
        p.drawString(1*inch, y_position, "Kunlik statistikalar:")
        y_position -= 0.3*inch
        
        p.setFont("Helvetica", 8)
        for i in range(7):
            day = week_start + timedelta(days=i)
            day_movements = movements.filter(created_at__date=day)
            if day_movements.exists():
                income = day_movements.filter(movement_type=MovementType.INCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0
                outcome = day_movements.filter(movement_type=MovementType.OUTCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0
                
                if y_position < 1*inch:
                    p.showPage()
                    p.setFont("Helvetica", 8)
                    y_position = height - 1*inch
                
                p.drawString(1.2*inch, y_position, f"{day.strftime('%A, %d.%m')}: {day_movements.count()} harakat, Kirim: {income}, Chiqim: {outcome}")
                y_position -= 0.2*inch
        
        # Top mahsulotlar
        p.setFont("Helvetica-Bold", 10)
        p.drawString(1*inch, y_position, "Eng faol mahsulotlar:")
        y_position -= 0.3*inch
        
        p.setFont("Helvetica", 8)
        product_stats = movements.values('product__name').annotate(
            total_quantity=Sum('quantity')
        ).order_by('-total_quantity')[:10]
        
        for stat in product_stats:
            if y_position < 1*inch:
                p.showPage()
                p.setFont("Helvetica", 8)
                y_position = height - 1*inch
            
            p.drawString(1.2*inch, y_position, f"{stat['product__name']}: {stat['total_quantity']} dona")
            y_position -= 0.2*inch
    
    elif report_type == 'yearly':
        # Yillik hisobot
        today = timezone.now().date()
        current_year = today.year
        year_start = date(current_year, 1, 1)
        year_end = date(current_year, 12, 31)
        
        movements = InventoryMovement.objects.filter(
            created_at__date__gte=year_start,
            created_at__date__lte=year_end
        )
        
        p.drawString(1*inch, y_position, f"Yil: {current_year}")
        y_position -= 0.3*inch
        p.drawString(1*inch, y_position, f"Jami harakatlar: {movements.count()}")
        y_position -= 0.4*inch
        
        # Oylik statistikalar
        p.setFont("Helvetica-Bold", 10)
        p.drawString(1*inch, y_position, "Oylik statistikalar:")
        y_position -= 0.3*inch
        
        p.setFont("Helvetica", 8)
        for month in range(1, 13):
            month_start = date(current_year, month, 1)
            if month == 12:
                month_end = date(current_year, 12, 31)
            else:
                month_end = date(current_year, month + 1, 1) - timedelta(days=1)
            
            month_movements = movements.filter(
                created_at__date__gte=month_start,
                created_at__date__lte=month_end
            )
            
            if month_movements.exists():
                income = month_movements.filter(movement_type=MovementType.INCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0
                outcome = month_movements.filter(movement_type=MovementType.OUTCOME).aggregate(Sum('quantity'))['quantity__sum'] or 0
                
                if y_position < 1*inch:
                    p.showPage()
                    p.setFont("Helvetica", 8)
                    y_position = height - 1*inch
                
                p.drawString(1.2*inch, y_position, f"{month_start.strftime('%B')}: {month_movements.count()} harakat, Kirim: {income}, Chiqim: {outcome}")
                y_position -= 0.2*inch
        
        # Yillik umumiy statistikalar
        p.setFont("Helvetica-Bold", 10)
        p.drawString(1*inch, y_position, "Yillik umumiy statistikalar:")
        y_position -= 0.3*inch
        
        p.setFont("Helvetica", 8)
        total_products = Product.objects.filter(is_active=True).count()
        total_warehouses = Warehouse.objects.filter(is_active=True).count()
        total_value = sum(p.get_total_value() for p in Product.objects.filter(is_active=True))
        
        if y_position < 1*inch:
            p.showPage()
            p.setFont("Helvetica", 8)
            y_position = height - 1*inch
        
        p.drawString(1.2*inch, y_position, f"Jami mahsulotlar: {total_products}")
        y_position -= 0.2*inch
        p.drawString(1.2*inch, y_position, f"Jami omborlar: {total_warehouses}")
        y_position -= 0.2*inch
        p.drawString(1.2*inch, y_position, f"Jami qiymat: {total_value:,.0f} so'm")
        y_position -= 0.2*inch
    
    p.showPage()
    p.save()
    
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{report_type}_report_{timezone.now().date()}.pdf"'
    
    return response

from django.shortcuts import render, get_object_or_404
# ... boshqa importlar

@login_required
def dashboard_overview(request):
    # Umumiy dashboard
    if request.user.is_authenticated and request.user.is_administrator():
        products = Product.objects.filter(is_active=True)
        warehouses = Warehouse.objects.filter(is_active=True)
        movements = InventoryMovement.objects.all()[:10]
    else:
        if request.user.warehouse:
            products = Product.objects.filter(warehouse=request.user.warehouse, is_active=True)
            warehouses = Warehouse.objects.filter(pk=request.user.warehouse.pk)
            movements = InventoryMovement.objects.filter(
                Q(from_warehouse=request.user.warehouse) | 
                Q(to_warehouse=request.user.warehouse)
            )[:10]
        else:
            products = Product.objects.none()
            warehouses = Warehouse.objects.none()
            movements = InventoryMovement.objects.none()

    # Statistik ma'lumotlar
    total_products = products.count()
    total_value = sum(p.get_total_value() for p in products)
    low_stock = products.filter(quantity__lte=models.F('min_quantity')).count()

    context = {
        'total_products': total_products,
        'total_value': total_value,
        'low_stock': low_stock,
        'warehouses_count': warehouses.count(),
        'recent_movements': movements,
        'is_admin': request.user.is_administrator(),
    }

    return render(request, 'reports/overview.html', context)

    # Umumiy dashboard
    if request.user.is_authenticated and request.user.is_administrator():
        products = Product.objects.filter(is_active=True)
        warehouses = Warehouse.objects.filter(is_active=True)
        movements = InventoryMovement.objects.all()[:10]
    else:
        if request.user.warehouse:
            products = Product.objects.filter(warehouse=request.user.warehouse, is_active=True)
            warehouses = Warehouse.objects.filter(pk=request.user.warehouse.pk)
            movements = InventoryMovement.objects.filter(
                Q(from_warehouse=request.user.warehouse) | 
                Q(to_warehouse=request.user.warehouse)
            )[:10]
        else:
            products = Product.objects.none()
            warehouses = Warehouse.objects.none()
            movements = InventoryMovement.objects.none()
    
    # Statistik ma'lumotlar
    total_products = products.count()
    total_value = sum(p.get_total_value() for p in products)
    low_stock = products.filter(quantity__lte=models.F('min_quantity')).count()
    
    context = {
        'total_products': total_products,
        'total_value': total_value,
        'low_stock': low_stock,
        'warehouses_count': warehouses.count(),
        'recent_movements': movements,
        'is_admin': request.user.is_administrator(),
    }
    
    return render(request, 'reports/overview.html', context)