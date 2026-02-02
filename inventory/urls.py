from django.urls import path
from . import views

app_name = 'inventory'

urlpatterns = [
    path('', views.movement_list, name='movement_list'),
    path('income/', views.income_create, name='income_create'),
    path('outcome/', views.outcome_create, name='outcome_create'),
    path('transfer/', views.transfer_create, name='transfer_create'),
    path('adjustment/', views.adjustment_create, name='adjustment_create'),
    path('<int:pk>/', views.movement_detail, name='movement_detail'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
]
