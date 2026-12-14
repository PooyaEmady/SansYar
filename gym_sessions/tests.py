from datetime import time
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import SimpleTestCase

from .validators import (
    validate_session_time_range,
    validate_session_capacity,
    validate_session_price,
)
from .forms import SessionDetailsForm


class SessionTimeValidationTests(SimpleTestCase):

    def test_valid_session_time(self):
        validate_session_time_range(time(9, 0), time(10, 0))

    def test_session_can_start_at_opening_time(self):
        validate_session_time_range(time(7, 0), time(8, 0))

    def test_session_can_end_at_closing_time(self):
        validate_session_time_range(time(22, 0), time(23, 0))

    def test_start_before_opening_time_is_invalid(self):
        with self.assertRaises(ValidationError):
            validate_session_time_range(time(6, 0), time(8, 0))

    def test_end_after_closing_time_is_invalid(self):
        with self.assertRaises(ValidationError):
            validate_session_time_range(time(22, 0), time(23, 30))

    def test_end_before_start_is_invalid(self):
        with self.assertRaises(ValidationError):
            validate_session_time_range(time(15, 0), time(14, 0))

    def test_midnight_crossing_is_invalid(self):
        with self.assertRaises(ValidationError):
            validate_session_time_range(time(22, 0), time(1, 0))


class SessionCapacityValidationTests(SimpleTestCase):

    def test_valid_capacity(self):
        validate_session_capacity(20)

    def test_minimum_capacity_is_valid(self):
        validate_session_capacity(1)

    def test_zero_capacity_is_invalid(self):
        with self.assertRaises(ValidationError):
            validate_session_capacity(0)

    def test_negative_capacity_is_invalid(self):
        with self.assertRaises(ValidationError):
            validate_session_capacity(-5)


class SessionPriceValidationTests(SimpleTestCase):

    def test_valid_price(self):
        validate_session_price(Decimal('150000'))

    def test_zero_price_is_valid(self):
        validate_session_price(Decimal('0'))

    def test_negative_price_is_invalid(self):
        with self.assertRaises(ValidationError):
            validate_session_price(Decimal('-100'))


class SessionDetailsFormTests(SimpleTestCase):

    def get_valid_data(self):
        return {
            'date': '2026-12-14',
            'start_time': '09:00',
            'end_time': '10:00',
            'capacity': '20',
            'price': '150000',
        }

    def test_valid_session_form(self):
        form = SessionDetailsForm(data=self.get_valid_data())
        self.assertTrue(form.is_valid(), form.errors)

    def test_invalid_time_range(self):
        data = self.get_valid_data()
        data['start_time'] = '15:00'
        data['end_time'] = '14:00'

        form = SessionDetailsForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn('__all__', form.errors)

    def test_zero_capacity_is_invalid(self):
        data = self.get_valid_data()
        data['capacity'] = '0'

        form = SessionDetailsForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn('capacity', form.errors)

    def test_negative_price_is_invalid(self):
        data = self.get_valid_data()
        data['price'] = '-100'

        form = SessionDetailsForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn('price', form.errors)

    def test_zero_price_is_valid(self):
        data = self.get_valid_data()
        data['price'] = '0'

        form = SessionDetailsForm(data=data)

        self.assertTrue(form.is_valid(), form.errors)
