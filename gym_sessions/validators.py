from datetime import time

from django.core.exceptions import ValidationError


OPENING_TIME = time(7, 0)
CLOSING_TIME = time(23, 0)


def validate_session_start_time(value):
    if not OPENING_TIME <= value < CLOSING_TIME:
        raise ValidationError(
            'Session must start between 07:00 and 23:00.'
        )


def validate_session_end_time(value):
    if not OPENING_TIME < value <= CLOSING_TIME:
        raise ValidationError(
            'Session must end after 07:00 and no later than 23:00.'
        )


def validate_session_time_range(start_time, end_time):
    if start_time is None or end_time is None:
        return

    validate_session_start_time(start_time)
    validate_session_end_time(end_time)

    if start_time >= end_time:
        raise ValidationError(
            'Session end time must be after start time.'
        )


def validate_session_capacity(value):
    if value < 1:
        raise ValidationError(
            'Session capacity must be at least 1.'
        )


def validate_session_price(value):
    if value < 0:
        raise ValidationError(
            'Session price cannot be negative.'
        )
