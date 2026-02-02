from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.dashboard_overview, name='dashboard'),
    path('daily/', views.daily_report, name='daily'),
    path('weekly/', views.weekly_report, name='weekly'),
    path('monthly/', views.monthly_report, name='monthly'),
    path('yearly/', views.yearly_report, name='yearly'),
    path('warehouse/', views.warehouse_report, name='warehouse'),
    path('warehouse/<int:warehouse_id>/', views.warehouse_report, name='warehouse_detail'),
    path('product-movement/', views.product_movement_report, name='product_movement'),
    path('pdf/<str:report_type>/', views.generate_pdf_report, name='pdf_report'),
]