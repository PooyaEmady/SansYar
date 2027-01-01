from django.shortcuts import render
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import role_required
from .models import Reservation
from .services import ReservationError, cancel_reservation, create_reservation
@login_required
@role_required("member")   
@require_POST
def reserve_session(request, session_id):
    try:
        res = create_reservation(request.user, session_id)
        messages.success(request, "رزرو ثبت شد. برای قطعی‌شدن، پرداخت آزمایشی را انجام دهید.")
        return redirect("payments:checkout", reservation_id=res.id)
    except ReservationError as e:
        messages.error(request, str(e))
        return redirect("reservations:my_reservations")


@login_required
def my_reservations(request):
    items = Reservation.objects.filter(user=request.user).select_related("session")
    return render(request, "reservations/my_reservations.html", {"items": items})


@login_required
@require_POST
def cancel(request, reservation_id):
    try:
        cancel_reservation(request.user, reservation_id)
        messages.success(request, "رزرو لغو شد.")
    except ReservationError as e:
        messages.error(request, str(e))
    return redirect("reservations:my_reservations")