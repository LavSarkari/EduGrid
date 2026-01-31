"""
URL configuration for edugrid_backend project.
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

urlpatterns = [
    path('django-admin/', admin.site.urls),
    
    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    
    # API Endpoints
    path('api/v1/auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/v1/', include('accounts.urls')),
    path('api/v1/', include('universities.urls')),
    path('api/v1/', include('faculty.urls')),
    path('api/v1/', include('rooms.urls')),
    path('api/v1/', include('batches.urls')),
    path('api/v1/', include('subjects.urls')),
    path('api/v1/', include('curriculum.urls')),
    path('api/v1/timetables/', include('timetables.urls')),
    path('api/v1/', include('conflicts.urls')),
    path('api/v1/import/', include('imports.urls')),
    path('api/v1/', include('students.urls')),
]
