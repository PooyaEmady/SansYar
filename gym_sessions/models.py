from django.db import models

from .validators import (
    validate_session_capacity,
    validate_session_price,
    validate_session_time_range,
)


class Session(models.Model):

    date = models.DateField()

    start_time = models.TimeField()

    end_time = models.TimeField()

    capacity = models.PositiveIntegerField(
        validators=[validate_session_capacity]
    )

    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[validate_session_price]
    )

    class Meta:
        ordering = ['date', 'start_time']

    def clean(self):
        super().clean()

        validate_session_time_range(
            self.start_time,
            self.end_time
        )

    def __str__(self):
        return f'{self.date} - {self.start_time}'
