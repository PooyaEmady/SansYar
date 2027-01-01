from django.db import models
from django.conf import settings

class Reservation(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "در انتظار پرداخت"
        CONFIRMED = "confirmed", "قطعی‌شده"
        CANCELLED = "cancelled", "لغوشده"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reservations",
    )
    session = models.ForeignKey(
        "gym_sessions.Session",
        on_delete=models.CASCADE,
        related_name="reservations",
    )
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING
    )
    final_price = models.DecimalField(max_digits=10, decimal_places=0, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "session"],
                condition=~models.Q(status="cancelled"),
                name="unique_active_reservation_per_user_session",
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.session} ({self.status})"
