from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    # Available user roles
    class Role(models.TextChoices):
        MEMBER = 'member', 'Member'
        MANAGER = 'manager', 'Manager'
        RECEPTION = 'reception', 'Reception'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.MEMBER
    )

    # Synchronize staff access with user role
    def save(self, *args, **kwargs):
        update_fields = kwargs.get('update_fields')

        if update_fields is not None:
            update_fields = list(update_fields)

        if (
            update_fields is None
            or 'role' in update_fields
            or 'is_superuser' in update_fields
            or 'is_staff' in update_fields
        ):
            self.is_staff = (
                self.role == self.Role.MANAGER
                or self.is_superuser
            )

            # Include staff status in partial updates
            if update_fields is not None:
                if 'is_staff' not in update_fields:
                    update_fields.append('is_staff')

                kwargs['update_fields'] = update_fields

        super().save(*args, **kwargs)

    # Display the username
    def __str__(self):
        return self.username