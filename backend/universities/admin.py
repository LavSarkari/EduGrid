from django.contrib import admin
from .models import University, Course, Department


from .forms import UniversityCreationForm

@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'admin', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'code')
    
    def get_form(self, request, obj=None, **kwargs):
        """
        Use custom form for creation (add view) to include admin user fields.
        Use default form for editing (change view).
        """
        if obj is None:
            kwargs['form'] = UniversityCreationForm
        return super().get_form(request, obj, **kwargs)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'university', 'duration_years', 'is_active')
    list_filter = ('is_active', 'university', 'duration_years')
    search_fields = ('name', 'code')


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'university', 'course', 'hod', 'is_active')
    list_filter = ('is_active', 'university', 'course')
    search_fields = ('name', 'code')

