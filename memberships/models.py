from datetime import timedelta

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


# Available membership plans
class MembershipPlan(models.Model):

    name = models.CharField(max_length=100, unique=True)

    duration_days = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )

    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # Sort plans by duration
    class Meta:
        ordering = ['duration_days']

    def __str__(self):
        return self.name


# User membership records
class Membership(models.Model):

    # Relationships with user and membership plan
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='memberships'
    )

    plan = models.ForeignKey(
        MembershipPlan,
        on_delete=models.PROTECT,
        related_name='memberships'
    )

    # Membership dates and purchase details
    start_date = models.DateField(default=timezone.localdate)
    duration_days = models.PositiveIntegerField(editable=False)
    end_date = models.DateField(editable=False)

    price_paid = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        editable=False
    )

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # Display newest memberships first
    class Meta:
        ordering = ['-start_date']

    def save(self, *args, **kwargs):

        # Preserve plan details at creation
        if self._state.adding:
            self.duration_days = self.plan.duration_days
            self.price_paid = self.plan.price

        # Calculate the inclusive expiration date
        self.end_date = self.start_date + timedelta(
            days=self.duration_days - 1
        )

        # Include expiration date in partial updates
        if 'update_fields' in kwargs and kwargs['update_fields'] is not None:
            if 'start_date' in kwargs['update_fields']:
                update_fields = list(kwargs['update_fields'])

                if 'end_date' not in update_fields:
                    update_fields.append('end_date')

                kwargs['update_fields'] = update_fields

        super().save(*args, **kwargs)

    # Check current membership validity
    @property
    def is_valid(self):
        today = timezone.localdate()

        return (
            self.is_active
            and self.start_date <= today <= self.end_date
        )

    def __str__(self):
        return f'{self.user.username} - {self.plan.name}'