from django.urls import path
from . import views
from .api import onboarding, hod_management, teacher_management

app_name = 'accounts'

urlpatterns = [
    # Auth endpoints
    path('auth/register/', views.register, name='register'),
    path('auth/login/', views.login, name='login'),
    path('users/me/', views.get_current_user, name='current_user'),
    path('users/update-profile/', views.update_profile, name='update_profile'),
    path('users/change-password/', views.change_password, name='change_password'),
    
    # Users list
    path('users/', views.UserListCreateView.as_view(), name='user_list'),
    
    # Onboarding for HoD
    path('onboarding/department/', onboarding.get_department_info, name='department_info'),
    path('onboarding/submit/', onboarding.submit_onboarding_data, name='submit_onboarding'),
    
    # HOD management (for university admin)
    path('hods/', hod_management.list_hods, name='list_hods'),
    path('hods/create/', hod_management.create_hod, name='create_hod'),
    path('hods/<int:hod_id>/', hod_management.update_hod, name='update_hod'),
    path('hods/<int:hod_id>/delete/', hod_management.delete_hod, name='delete_hod'),
    path('hods/assign/', hod_management.assign_hod_to_department, name='assign_hod'),
    
    # Teacher management (for HOD)
    path('teachers/', teacher_management.list_teachers, name='list_teachers'),
    path('teachers/create/', teacher_management.create_teacher, name='create_teacher'),
    path('teachers/<int:faculty_id>/', teacher_management.update_teacher, name='update_teacher'),
    path('teachers/<int:faculty_id>/remove/', teacher_management.remove_teacher_from_department, name='remove_teacher'),
]
