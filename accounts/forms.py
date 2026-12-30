from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class SignUpForm(UserCreationForm):

    # Required email address
    email = forms.EmailField(required=True)

    # Registration fields
    class Meta:
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
        )

    # Prevent duplicate email addresses
    def clean_email(self):
        email = self.cleaned_data['email']

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'This email is already registered.'
            )

        return email

    # Register new users as members
    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.MEMBER

        if commit:
            user.save()

        return user
    
# Form for editing personal information
class ProfileEditForm(forms.ModelForm):

    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')

    # Prevent duplicate email addresses
    def clean_email(self):
        email = self.cleaned_data['email']

        if User.objects.filter(
            email__iexact=email
            ).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError(
                'This email is already registered.'
            )

        return email
    