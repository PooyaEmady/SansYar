from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    class Role(models.TextChoices):
        MEMBER = 'member', 'Member'
        MANAGER = 'manager', 'Manager'
        RECEPTION = 'reception', 'Reception'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.MEMBER
    )

    def __str__(self):
        return self.username