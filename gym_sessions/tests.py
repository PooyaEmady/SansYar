from datetime import date, time
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.urls import reverse

from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase

User = get_user_model()

from .validators import (
    validate_session_time_range,
    validate_session_capacity,
    validate_session_price,
)
from .forms import SessionDetailsForm
from .models import Session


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


class SessionModelTests(TestCase):

    def get_valid_session(self, **kwargs):
        data = {
            'date': '2026-12-15',
            'start_time': time(9, 0),
            'end_time': time(10, 0),
            'capacity': 20,
            'price': Decimal('150000'),
        }

        data.update(kwargs)

        return Session(**data)

    def test_valid_session_can_be_saved(self):
        session = self.get_valid_session()

        session.full_clean()
        session.save()

        self.assertEqual(Session.objects.count(), 1)

    def test_session_can_use_opening_and_closing_times(self):
        session = self.get_valid_session(
            start_time=time(7, 0),
            end_time=time(23, 0)
        )

        session.full_clean()

    def test_start_before_opening_time_is_invalid(self):
        session = self.get_valid_session(
            start_time=time(6, 0)
        )

        with self.assertRaises(ValidationError):
            session.full_clean()

    def test_end_after_closing_time_is_invalid(self):
        session = self.get_valid_session(
            end_time=time(23, 30)
        )

        with self.assertRaises(ValidationError):
            session.full_clean()

    def test_end_before_start_is_invalid(self):
        session = self.get_valid_session(
            start_time=time(15, 0),
            end_time=time(14, 0)
        )

        with self.assertRaises(ValidationError):
            session.full_clean()

    def test_zero_capacity_is_invalid(self):
        session = self.get_valid_session(capacity=0)

        with self.assertRaises(ValidationError):
            session.full_clean()

    def test_negative_price_is_invalid(self):
        session = self.get_valid_session(
            price=Decimal('-100')
        )

        with self.assertRaises(ValidationError):
            session.full_clean()

    def test_zero_price_is_valid(self):
        session = self.get_valid_session(
            price=Decimal('0')
        )

        session.full_clean()


class SessionAdminPermissionTests(TestCase):

    def setUp(self):
        self.manager = User.objects.create_user(
            username='sessionmanager',
            password='Test123456!',
            role=User.Role.MANAGER,
        )

        self.member = User.objects.create_user(
            username='sessionmember',
            password='Test123456!',
            role=User.Role.MEMBER,
        )

        self.reception = User.objects.create_user(
            username='sessionreception',
            password='Test123456!',
            role=User.Role.RECEPTION,
        )

        self.session = Session.objects.create(
            date=date(2026, 12, 15),
            start_time=time(9, 0),
            end_time=time(10, 0),
            capacity=20,
            price=Decimal('150000'),
        )

    def test_manager_can_view_sessions(self):
        self.client.force_login(self.manager)

        response = self.client.get(
            reverse('admin:gym_sessions_session_changelist')
        )

        self.assertEqual(response.status_code, 200)

    def test_manager_can_add_session(self):
        self.client.force_login(self.manager)

        response = self.client.get(
            reverse('admin:gym_sessions_session_add')
        )

        self.assertEqual(response.status_code, 200)

    def test_manager_can_change_session(self):
        self.client.force_login(self.manager)

        response = self.client.get(
            reverse(
                'admin:gym_sessions_session_change',
                args=[self.session.id]
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_manager_cannot_delete_session(self):
        self.client.force_login(self.manager)

        response = self.client.get(
            reverse(
                'admin:gym_sessions_session_delete',
                args=[self.session.id]
            )
        )

        self.assertEqual(response.status_code, 403)

    def test_member_cannot_access_session_admin(self):
        self.client.force_login(self.member)

        response = self.client.get(
            reverse('admin:gym_sessions_session_changelist')
        )

        self.assertEqual(response.status_code, 302)

    def test_reception_cannot_access_session_admin(self):
        self.client.force_login(self.reception)

        response = self.client.get(
            reverse('admin:gym_sessions_session_changelist')
        )

        self.assertEqual(response.status_code, 302)
