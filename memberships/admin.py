from django.contrib import admin

from .models import Membership, MembershipPlan


# Restrict membership management to managers
class ManagerAdmin(admin.ModelAdmin):

    def has_manager_access(self, request):
        user = request.user

        return (
            user.is_active
            and user.is_staff
            and (user.is_superuser or user.role == 'manager')
        )

    def has_module_permission(self, request):
        return self.has_manager_access(request)

    def has_view_permission(self, request, obj=None):
        return self.has_manager_access(request)

    def has_add_permission(self, request):
        return self.has_manager_access(request)

    def has_change_permission(self, request, obj=None):
        return self.has_manager_access(request)

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


# Manage available membership plans
@admin.register(MembershipPlan)
class MembershipPlanAdmin(ManagerAdmin):

    list_display = ('name', 'duration_days', 'price', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)


# Manage user membership records
@admin.register(Membership)
class MembershipAdmin(ManagerAdmin):

    list_display = (
        'user', 'plan', 'start_date',
        'end_date', 'price_paid', 'is_active',
    )

    list_filter = ('is_active', 'plan')
    search_fields = ('user__username', 'user__email', 'plan__name')

    # Prevent manual editing of calculated fields
    readonly_fields = (
        'duration_days', 'end_date', 'price_paid', 'created_at',
    )