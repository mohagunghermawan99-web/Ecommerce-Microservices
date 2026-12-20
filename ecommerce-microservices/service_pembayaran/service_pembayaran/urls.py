from django.urls import path
from payment import views

urlpatterns = [
    path('pembayaran', views.pembayaran_list),
    path('pembayaran/<int:pk>', views.pembayaran_detail),
    path('pembayaran/<int:pk>/status', views.pembayaran_status),
]