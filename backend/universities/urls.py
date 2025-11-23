from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UniversityViewSet, CourseViewSet, DepartmentViewSet

router = DefaultRouter()
router.register(r'universities', UniversityViewSet, basename='university')
router.register(r'courses', CourseViewSet, basename='course')
router.register(r'departments', DepartmentViewSet, basename='department')

urlpatterns = [
    path('', include(router.urls)),
]

