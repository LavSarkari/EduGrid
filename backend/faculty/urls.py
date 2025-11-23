from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import FacultyViewSet, FacultyAvailabilityViewSet, FacultyWorkloadConstraintsViewSet

router = DefaultRouter()
router.register(r'faculty', FacultyViewSet, basename='faculty')
router.register(r'faculty-availability', FacultyAvailabilityViewSet, basename='faculty-availability')
router.register(r'faculty-workload-constraints', FacultyWorkloadConstraintsViewSet, basename='faculty-workload-constraints')

urlpatterns = [
    path('', include(router.urls)),
]

