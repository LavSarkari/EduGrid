from django.urls import path
from . import views
from .api import onboarding, hod_management

app_name = 'accounts'

urlpatterns = [
    path('auth/register/', views.register, name='register'),
    path('auth/login/', views.login, name='login'),
    path('users/me/', views.get_current_user, name='current_user'),
    path('users/', views.UserListCreateView.as_view(), name='user_list'),
    # Onboarding endpoints
    path('onboarding/status/', onboarding.get_onboarding_status, name='onboarding_status'),
    path('onboarding/submit/', onboarding.submit_onboarding_data, name='submit_onboarding'),
    path('onboarding/department/', onboarding.get_department_info, name='department_info'),
    # HoD Management endpoints (for university admin)
    path('hods/', hod_management.list_hods, name='list_hods'),
    path('hods/create/', hod_management.create_hod, name='create_hod'),
    path('hods/<int:hod_id>/', hod_management.update_hod, name='update_hod'),
    path('hods/<int:hod_id>/delete/', hod_management.delete_hod, name='delete_hod'),
    path('hods/assign/', hod_management.assign_hod_to_department, name='assign_hod'),
]

