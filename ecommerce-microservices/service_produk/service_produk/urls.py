from django.urls import path
from katalog import views

urlpatterns = [
    path('produk', views.produk_list),
    path('produk/<int:pk>', views.produk_detail),
]