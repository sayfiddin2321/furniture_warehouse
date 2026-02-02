from django.urls import path
from . import views

app_name = 'warehouses'

urlpatterns = [
    path('', views.warehouse_list, name='list'),
    path('<int:pk>/', views.warehouse_detail, name='detail'),
    path('create/', views.warehouse_create, name='create'),
    path('<int:pk>/edit/', views.warehouse_edit, name='edit'),
    path('<int:pk>/delete/', views.warehouse_delete, name='delete'),
]