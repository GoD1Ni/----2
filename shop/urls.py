from django.contrib import admin
from django.urls import include, path

admin.site.site_header = 'Панель управления магазином'
admin.site.site_title = 'Shop Admin'
admin.site.index_title = 'Управление магазином'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('cart/', include('cart.urls')),
    path('', include('orders.urls')),
    path('', include('catalog.urls')),
]
