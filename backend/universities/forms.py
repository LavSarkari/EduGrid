from django import forms
from .models import University
from accounts.models import User
from django.core.exceptions import ValidationError

class UniversityCreationForm(forms.ModelForm):
    """
    Form for creating a University along with its Admin user in Django Admin.
    """
    admin_email = forms.EmailField(required=True, help_text="Email for the University Admin")
    admin_password = forms.CharField(widget=forms.PasswordInput, required=True, help_text="Password for the University Admin")
    admin_first_name = forms.CharField(required=False)
    admin_last_name = forms.CharField(required=False)

    class Meta:
        model = University
        fields = ('name', 'code', 'address', 'contact_email', 'contact_phone', 'is_active')

    def clean_admin_email(self):
        email = self.cleaned_data.get('admin_email')
        if User.objects.filter(email=email).exists():
            raise ValidationError("A user with this email already exists.")
        return email

    def save(self, commit=True):
        # We override save to handle the creation of the admin user
        university = super().save(commit=False)
        
        if commit:
            # Create the admin user first
            admin_email = self.cleaned_data['admin_email']
            admin_password = self.cleaned_data['admin_password']
            
            user = User.objects.create_user(
                username=admin_email,
                email=admin_email,
                password=admin_password,
                first_name=self.cleaned_data.get('admin_first_name', ''),
                last_name=self.cleaned_data.get('admin_last_name', ''),
                role='university_admin'
            )
            
            # Save university and link admin
            university.admin = user
            university.save()
            
            # Link user to university
            user.university = university
            user.save()
            
        return university
