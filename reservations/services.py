from django.db import transaction
from django.utils import timezone

from gym_sessions.models import Session
from .models import Reservation


class ReservationError(Exception):
    """ خطا"""
#پیام خطا که مستقیم به کاربر نشون داده می‌شه

def get_user_membership(user):
    """آخرین عضویت کاربر را برمی‌گرداند (اگر باشد)."""

    return user.memberships.order_by("-id").first()


@transaction.atomic
def create_reservation(user, session_id):
    # قفل ردیف سانس برای جلوگیری از رزرو بیش‌ازظرفیت در درخواست‌های هم‌زمان
    try:
        session = Session.objects.select_for_update().get(pk=session_id)
    except Session.DoesNotExist:
        raise ReservationError("سانس مورد نظر پیدا نشد.")

    # ۱) سانس فعال و آینده باشد
    if not session.is_active:
        raise ReservationError("این سانس فعال نیست.")
    start = timezone.make_aware(
        timezone.datetime.combine(session.date, session.start_time)
    )
    if start <= timezone.now():
        raise ReservationError("زمان این سانس گذشته است.")

    # ۲) عضویت معتبر
    membership = get_user_membership(user)
    if membership is None or not membership.is_valid:
        raise ReservationError("عضویت شما معتبر نیست.")

    # ۳) رزرو تکراری
    exists = Reservation.objects.filter(user=user, session=session).exclude(
        status=Reservation.Status.CANCELLED
    ).exists()
    if exists:
        raise ReservationError("شما قبلاً این سانس را رزرو کرده‌اید.")

    # ۴) ظرفیت
    taken = session.reservations.exclude(
        status=Reservation.Status.CANCELLED
    ).count()
    if taken >= session.capacity:
        raise ReservationError("ظرفیت این سانس تکمیل است.")

    return Reservation.objects.create(
        user=user, session=session, final_price=session.price
    )

@transaction.atomic
def cancel_reservation(user, reservation_id):
    try:
        res = Reservation.objects.select_for_update().get(
            pk=reservation_id, user=user
        )
    except Reservation.DoesNotExist:
        raise ReservationError("رزرو پیدا نشد.")
    if res.status == Reservation.Status.CANCELLED:
        raise ReservationError("این رزرو قبلاً لغو شده است.")
    res.status = Reservation.Status.CANCELLED
    res.cancelled_at = timezone.now()
    res.save()
    return res