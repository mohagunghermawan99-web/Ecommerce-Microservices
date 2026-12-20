from django.urls import path, re_path
from . import views

urlpatterns = [
    path('metrics', views.observability_dashboard),
    re_path(r'^(?P<path>.*)$', views.proxy_request),
]