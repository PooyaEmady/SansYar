from django.contrib import admin

from .models import Session


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):

    list_display = (
        'date',
        'start_time',
        'end_time',
        'capacity',
        'price',
    )

    list_filter = ('date',)

    ordering = ('date', 'start_time')

    def has_module_permission(self, request):
        return (
            request.user.is_superuser
            or request.user.role == 'manager'
        )

    def has_view_permission(self, request, obj=None):
        return (
            request.user.is_superuser
            or request.user.role == 'manager'
        )

    def has_add_permission(self, request):
        return (
            request.user.is_superuser
            or request.user.role == 'manager'
        )

    def has_change_permission(self, request, obj=None):
        return (
            request.user.is_superuser
            or request.user.role == 'manager'
        )

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser
