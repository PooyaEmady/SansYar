from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.test import TestCase, RequestFactory
from django.urls import reverse

from accounts.decorators import role_required

User = get_user_model()


class AccountRegistrationTests(TestCase):

    def setUp(self):
        self.register_url = reverse('accounts:register')
        self.password = 'Secure-Test-Pass!2026'

    def test_successful_registration(self):
        response = self.client.post(self.register_url, {
            'username': 'newmember',
            'first_name': 'New',
            'last_name': 'Member',
            'email': 'newmember@example.com',
            'password1': self.password,
            'password2': self.password,
        })

        self.assertRedirects(
            response,
            reverse('accounts:profile')
        )

        user = User.objects.get(username='newmember')

        self.assertEqual(user.role, User.Role.MEMBER)
        self.assertTrue(user.check_password(self.password))
        self.assertTrue(
            '_auth_user_id' in self.client.session
        )

    def test_duplicate_email_registration(self):
        User.objects.create_user(
            username='existing',
            email='existing@example.com',
            password=self.password,
        )

        response = self.client.post(self.register_url, {
            'username': 'newmember',
            'first_name': 'New',
            'last_name': 'Member',
            'email': 'EXISTING@example.com',
            'password1': self.password,
            'password2': self.password,
        })

        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context['form'],
            'email',
            'This email is already registered.'
        )

        self.assertFalse(
            User.objects.filter(username='newmember').exists()
        )


class AccountAuthenticationTests(TestCase):

    def setUp(self):
        self.password = 'Secure-Test-Pass!2026'

        self.user = User.objects.create_user(
            username='testmember',
            email='testmember@example.com',
            password=self.password,
        )

    def test_successful_login(self):
        response = self.client.post(
            reverse('accounts:login'),
            {
                'username': 'testmember',
                'password': self.password,
            }
        )

        self.assertRedirects(
            response,
            reverse('accounts:profile')
        )

    def test_invalid_login(self):
        response = self.client.post(
            reverse('accounts:login'),
            {
                'username': 'testmember',
                'password': 'WrongPassword123!',
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['form'].is_valid())
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_successful_logout(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('accounts:logout')
        )

        self.assertRedirects(
            response,
            reverse('accounts:login')
        )

        self.assertNotIn('_auth_user_id', self.client.session)


class AccountProfileTests(TestCase):

    def setUp(self):
        self.profile_url = reverse('accounts:profile')

        self.user = User.objects.create_user(
            username='profileuser',
            email='profile@example.com',
            password='Secure-Test-Pass!2026',
        )

    def test_authenticated_user_can_view_profile(self):
        self.client.force_login(self.user)

        response = self.client.get(self.profile_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['user'], self.user)

    def test_anonymous_user_cannot_view_profile(self):
        response = self.client.get(self.profile_url)

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            response.url.startswith(reverse('accounts:login'))
        )


class AccountPermissionTests(TestCase):

    def setUp(self):
        self.member = User.objects.create_user(
            username='adminblockedmember',
            email='adminblockedmember@example.com',
            password='Secure-Test-Pass!2026',
            role=User.Role.MEMBER,
        )

    def test_member_cannot_access_django_admin(self):
        self.client.force_login(self.member)

        response = self.client.get('/admin/')

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            response.url.startswith('/admin/login/')
        )



class RoleRequiredDecoratorTests(TestCase):

    def setUp(self):
        self.factory = RequestFactory()

        @role_required(
            User.Role.MANAGER,
            User.Role.RECEPTION,
        )
        def protected_view(request):
            return HttpResponse("Access granted")

        self.protected_view = protected_view

        self.manager = User.objects.create_user(
            username='testmanager',
            password='Secure-Test-Pass!2026',
            role=User.Role.MANAGER,
        )

        self.reception = User.objects.create_user(
            username='testreception',
            password='Secure-Test-Pass!2026',
            role=User.Role.RECEPTION,
        )

        self.member = User.objects.create_user(
            username='testrolemember',
            password='Secure-Test-Pass!2026',
            role=User.Role.MEMBER,
        )

    def test_manager_has_access(self):
        request = self.factory.get('/protected/')
        request.user = self.manager

        response = self.protected_view(request)

        self.assertEqual(response.status_code, 200)

    def test_reception_has_access(self):
        request = self.factory.get('/protected/')
        request.user = self.reception

        response = self.protected_view(request)

        self.assertEqual(response.status_code, 200)

    def test_member_is_denied(self):
        request = self.factory.get('/protected/')
        request.user = self.member

        with self.assertRaises(PermissionDenied):
            self.protected_view(request)

    def test_anonymous_user_is_redirected(self):
        request = self.factory.get('/protected/')
        request.user = AnonymousUser()

        response = self.protected_view(request)

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            response.url.startswith('/accounts/login/')
        )





class UserRoleStaffTests(TestCase):

    def test_manager_is_staff(self):
        user = User.objects.create_user(
            username='staffmanager',
            password='Test123456!',
            role=User.Role.MANAGER,
        )

        self.assertTrue(user.is_staff)

    def test_member_is_not_staff(self):
        user = User.objects.create_user(
            username='staffmember',
            password='Test123456!',
            role=User.Role.MEMBER,
        )

        self.assertFalse(user.is_staff)

    def test_reception_is_not_staff(self):
        user = User.objects.create_user(
            username='staffreception',
            password='Test123456!',
            role=User.Role.RECEPTION,
        )

        self.assertFalse(user.is_staff)

    def test_superuser_is_staff(self):
        user = User.objects.create_superuser(
            username='staffadmin',
            email='admin@example.com',
            password='Test123456!',
        )

        self.assertTrue(user.is_staff)

    def test_staff_status_changes_with_role(self):
        user = User.objects.create_user(
            username='rolechange',
            password='Test123456!',
            role=User.Role.MEMBER,
        )

        user.role = User.Role.MANAGER
        user.save()

        user.refresh_from_db()
        self.assertTrue(user.is_staff)

        user.role = User.Role.MEMBER
        user.save()

        user.refresh_from_db()
        self.assertFalse(user.is_staff)

    def test_staff_status_updates_with_update_fields(self):
        user = User.objects.create_user(
            username='partialupdate',
            password='Test123456!',
            role=User.Role.MEMBER,
        )

        user.role = User.Role.MANAGER
        user.save(update_fields=['role'])

        user.refresh_from_db()

        self.assertTrue(user.is_staff)
