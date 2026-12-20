from django.urls import path
from order import views

urlpatterns = [
    path('pesanan', views.pesanan_list),
    path('pesanan/<int:pk>', views.pesanan_detail),
]