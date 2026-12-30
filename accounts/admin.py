from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


# Register the custom user model
@admin.register(User)
class CustomUserAdmin(UserAdmin):

    # Columns displayed in the user list
    list_display = (
        'username',
        'email',
        'first_name',
        'last_name',
        'role',
        'is_staff',
    )

    # Include role in the user editing form
    fieldsets = UserAdmin.fieldsets + (
        ('SansYar Information', {
            'fields': ('role',),
        }),
    )

    # Include role in the user creation form
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {
            'fields': ('role',),
        }),
    )