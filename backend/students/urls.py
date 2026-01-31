from django.urls import path
from .views import select_elective, get_available_electives

urlpatterns = [
    path('students/electives/select/', select_elective, name='select-elective'),
    path('students/electives/available/', get_available_electives, name='get-available-electives'),
]
