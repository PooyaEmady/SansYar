from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from .models import Membership, MembershipPlan

User = get_user_model()


class MembershipTests(TestCase):

    # Prepare test user and membership plan
    def setUp(self):
        self.user = User.objects.create_user(
            username='membershipuser',
            password='Secure-Test-Pass!2026',
        )

        self.plan = MembershipPlan.objects.create(
            name='Monthly',
            duration_days=30,
            price=Decimal('1500000'),
        )

    # Create a membership with optional fields
    def create_membership(self, **kwargs):
        return Membership.objects.create(
            user=self.user,
            plan=self.plan,
            **kwargs
        )

    # Verify expiration date calculation
    def test_membership_end_date(self):
        membership = self.create_membership()

        self.assertEqual(membership.duration_days, 30)
        self.assertEqual(
            membership.end_date,
            membership.start_date + timedelta(days=29)
        )

    # Verify stored membership price
    def test_membership_saves_plan_price(self):
        membership = self.create_membership()

        self.assertEqual(
            membership.price_paid,
            Decimal('1500000')
        )

    # Preserve existing membership details after plan changes
    def test_plan_changes_do_not_affect_existing_membership(self):
        membership = self.create_membership()

        self.plan.price = Decimal('2000000')
        self.plan.duration_days = 60
        self.plan.save()

        membership.refresh_from_db()

        self.assertEqual(membership.price_paid, Decimal('1500000'))
        self.assertEqual(membership.duration_days, 30)

    # Verify validity on the first day
    def test_membership_is_valid_on_start_date(self):
        membership = self.create_membership(
            start_date=timezone.localdate()
        )

        self.assertTrue(membership.is_valid)

    # Reject memberships that have not started
    def test_future_membership_is_not_valid(self):
        membership = self.create_membership(
            start_date=timezone.localdate() + timedelta(days=1)
        )

        self.assertFalse(membership.is_valid)

    # Reject expired memberships
    def test_expired_membership_is_not_valid(self):
        membership = self.create_membership(
            start_date=timezone.localdate() - timedelta(days=30)
        )

        self.assertFalse(membership.is_valid)

    # Reject inactive memberships
    def test_inactive_membership_is_not_valid(self):
        membership = self.create_membership(is_active=False)

        self.assertFalse(membership.is_valid)

    # Recalculate expiration after a start date change
    def test_end_date_updates_when_start_date_changes(self):
        membership = self.create_membership()

        new_start_date = membership.start_date + timedelta(days=5)

        membership.start_date = new_start_date
        membership.save(update_fields=['start_date'])

        membership.refresh_from_db()

        self.assertEqual(membership.start_date, new_start_date)
        self.assertEqual(
            membership.end_date,
            new_start_date + timedelta(days=29)
        )

    # Preserve stored dates during unrelated updates
    def test_unrelated_update_does_not_change_membership_dates(self):
        membership = self.create_membership()

        original_start = membership.start_date
        original_end = membership.end_date

        membership.start_date += timedelta(days=5)
        membership.is_active = False
        membership.save(update_fields=['is_active'])

        membership.refresh_from_db()

        self.assertEqual(membership.start_date, original_start)
        self.assertEqual(membership.end_date, original_end)

    # Verify validity on the last day
    def test_membership_is_valid_on_end_date(self):
        today = timezone.localdate()

        membership = self.create_membership(
            start_date=today - timedelta(days=29)
        )

        self.assertEqual(membership.end_date, today)
        self.assertTrue(membership.is_valid)

    # Validate minimum plan duration
    def test_zero_duration_is_invalid(self):
        self.plan.duration_days = 0

        with self.assertRaises(ValidationError):
            self.plan.full_clean()

    # Reject negative plan prices
    def test_negative_price_is_invalid(self):
        self.plan.price = Decimal('-1000')

        with self.assertRaises(ValidationError):
            self.plan.full_clean()

    # Verify single-day membership validity
    def test_one_day_membership(self):
        self.plan.duration_days = 1
        self.plan.save()

        membership = self.create_membership()

        self.assertEqual(
            membership.start_date,
            membership.end_date
        )

        self.assertTrue(membership.is_valid)

    # Preserve validity after plan deactivation
    def test_inactive_plan_preserves_membership(self):
        membership = self.create_membership()

        self.plan.is_active = False
        self.plan.save()

        membership.refresh_from_db()

        self.assertTrue(membership.is_valid)

    # Preserve original details on subsequent saves
    def test_membership_preserves_original_details_on_save(self):
        membership = self.create_membership()

        self.plan.price = Decimal('2000000')
        self.plan.duration_days = 60
        self.plan.save()

        membership.save()
        membership.refresh_from_db()

        self.assertEqual(membership.price_paid, Decimal('1500000'))
        self.assertEqual(membership.duration_days, 30)