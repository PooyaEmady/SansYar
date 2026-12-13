from django.contrib import admin

from .models import Membership, MembershipPlan


@admin.register(MembershipPlan)
class MembershipPlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'duration_days', 'price', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = (
        'user', 'plan', 'start_date',
        'end_date', 'price_paid', 'is_active',
    )
    list_filter = ('is_active', 'plan')
    search_fields = ('user__username', 'user__email', 'plan__name')
    readonly_fields = (
        'duration_days', 'end_date', 'price_paid', 'created_at',
    )
