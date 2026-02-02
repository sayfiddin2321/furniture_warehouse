"""
URL configuration for furniture_warehouse project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from reports.views import dashboard_overview

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', dashboard_overview, name='home'),
    path('accounts/', include('accounts.urls')),
    path('warehouses/', include('warehouses.urls')),
    path('categories/', include('categories.urls')),
    path('products/', include('products.urls')),
    path('inventory/', include('inventory.urls')),
    path('reports/', include('reports.urls')),
]

# Debug holatida media fayllar uchun
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Admin saytini sozlash
admin.site.site_header = "Mebel Ombori Boshqaruv Tizimi"
admin.site.site_title = "Mebel Ombori"
admin.site.index_title = "Administrator paneli"