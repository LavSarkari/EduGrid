from django.urls import path
from .views import TemplateView, PreviewView, ConfirmView

urlpatterns = [
    path('template/<str:import_type>/', TemplateView.as_view(), name='import-template'),
    path('preview/<str:import_type>/', PreviewView.as_view(), name='import-preview'),
    path('confirm/<str:import_type>/', ConfirmView.as_view(), name='import-confirm'),
]
