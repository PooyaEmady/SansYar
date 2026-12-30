from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.test import TestCase, RequestFactory
from django.urls import reverse

from accounts.decorators import role_required


User = get_user_model()


# Test user registration
class AccountRegistrationTests(TestCase):

    def setUp(self):
        # Prepare registration URL and test password
        self.register_url = reverse('accounts:register')
        self.password = 'Secure-Test-Pass!2026'

    # Check successful registration
    def test_successful_registration(self):
        response = self.client.post(self.register_url, {
            'username': 'newmember',
            'first_name': 'New',
            'last_name': 'Member',
            'email': 'newmember@example.com',
            'password1': self.password,
            'password2': self.password,
        })

        # Check redirection to profile
        self.assertRedirects(
            response,
            reverse('accounts:profile')
        )

        # Retrieve the registered user
        user = User.objects.get(username='newmember')

        # Verify user role, password and login session
        self.assertEqual(user.role, User.Role.MEMBER)
        self.assertTrue(user.check_password(self.password))
        self.assertTrue(
            '_auth_user_id' in self.client.session
        )

    # Check duplicate email validation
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

        # Verify the form displays the email error
        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context['form'],
            'email',
            'This email is already registered.'
        )

        # Ensure the invalid registration was not saved
        self.assertFalse(
            User.objects.filter(username='newmember').exists()
        )


# Test user login and logout
class AccountAuthenticationTests(TestCase):

    def setUp(self):
        # Create a test user
        self.password = 'Secure-Test-Pass!2026'

        self.user = User.objects.create_user(
            username='testmember',
            email='testmember@example.com',
            password=self.password,
        )

    # Check successful login
    def test_successful_login(self):
        response = self.client.post(
            reverse('accounts:login'),
            {
                'username': 'testmember',
                'password': self.password,
            }
        )

        # Verify redirection to profile
        self.assertRedirects(
            response,
            reverse('accounts:profile')
        )

    # Check login with an incorrect password
    def test_invalid_login(self):
        response = self.client.post(
            reverse('accounts:login'),
            {
                'username': 'testmember',
                'password': 'WrongPassword123!',
            }
        )

        # Verify login failure
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['form'].is_valid())
        self.assertNotIn('_auth_user_id', self.client.session)

    # Check successful logout
    def test_successful_logout(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('accounts:logout')
        )

        # Verify redirection to login
        self.assertRedirects(
            response,
            reverse('accounts:login')
        )

        # Ensure the user session is cleared
        self.assertNotIn('_auth_user_id', self.client.session)


# Test user profile access
class AccountProfileTests(TestCase):

    def setUp(self):
        # Prepare profile URL and test user
        self.profile_url = reverse('accounts:profile')

        self.user = User.objects.create_user(
            username='profileuser',
            email='profile@example.com',
            password='Secure-Test-Pass!2026',
        )

    # Check profile access for authenticated users
    def test_authenticated_user_can_view_profile(self):
        self.client.force_login(self.user)

        response = self.client.get(self.profile_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['user'], self.user)

    # Check profile access for anonymous users
    def test_anonymous_user_cannot_view_profile(self):
        response = self.client.get(self.profile_url)

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            response.url.startswith(reverse('accounts:login'))
        )


# Test Django admin access permissions
class AccountPermissionTests(TestCase):

    def setUp(self):
        self.member = User.objects.create_user(
            username='adminblockedmember',
            email='adminblockedmember@example.com',
            password='Secure-Test-Pass!2026',
            role=User.Role.MEMBER,
        )

    # Ensure regular members cannot access Django admin
    def test_member_cannot_access_django_admin(self):
        self.client.force_login(self.member)

        response = self.client.get('/admin/')

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            response.url.startswith('/admin/login/')
        )


# Test role-based access control
class RoleRequiredDecoratorTests(TestCase):

    def setUp(self):
        self.factory = RequestFactory()

        # Create a view protected by role requirements
        @role_required(
            User.Role.MANAGER,
            User.Role.RECEPTION,
        )
        def protected_view(request):
            return HttpResponse("Access granted")

        self.protected_view = protected_view

        # Create users with different roles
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

    # Managers should have access
    def test_manager_has_access(self):
        request = self.factory.get('/protected/')
        request.user = self.manager

        response = self.protected_view(request)

        self.assertEqual(response.status_code, 200)

    # Reception staff should have access
    def test_reception_has_access(self):
        request = self.factory.get('/protected/')
        request.user = self.reception

        response = self.protected_view(request)

        self.assertEqual(response.status_code, 200)

    # Regular members should be denied
    def test_member_is_denied(self):
        request = self.factory.get('/protected/')
        request.user = self.member

        with self.assertRaises(PermissionDenied):
            self.protected_view(request)

    # Anonymous users should be redirected to login
    def test_anonymous_user_is_redirected(self):
        request = self.factory.get('/protected/')
        request.user = AnonymousUser()

        response = self.protected_view(request)

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            response.url.startswith('/accounts/login/')
        )


# Test staff status synchronization with user roles
class UserRoleStaffTests(TestCase):

    # Managers should have staff access
    def test_manager_is_staff(self):
        user = User.objects.create_user(
            username='staffmanager',
            password='Test123456!',
            role=User.Role.MANAGER,
        )

        self.assertTrue(user.is_staff)

    # Members should not have staff access
    def test_member_is_not_staff(self):
        user = User.objects.create_user(
            username='staffmember',
            password='Test123456!',
            role=User.Role.MEMBER,
        )

        self.assertFalse(user.is_staff)

    # Reception staff should not have staff access
    def test_reception_is_not_staff(self):
        user = User.objects.create_user(
            username='staffreception',
            password='Test123456!',
            role=User.Role.RECEPTION,
        )

        self.assertFalse(user.is_staff)

    # Superusers should have staff access
    def test_superuser_is_staff(self):
        user = User.objects.create_superuser(
            username='staffadmin',
            email='admin@example.com',
            password='Test123456!',
        )

        self.assertTrue(user.is_staff)

    # Check staff status after changing user roles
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

    # Check staff status during partial updates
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


# Profile editing tests
class ProfileEditTests(TestCase):

    def setUp(self):
        self.url = reverse('accounts:profile_edit')

        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='Test123456!'
        )

        self.client.force_login(self.user)

    # Display existing profile information
    def test_profile_edit_page(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context['form'].instance,
            self.user
        )

    # Save profile changes
    def test_update_profile(self):
        response = self.client.post(self.url, {
            'first_name': 'Pari',
            'last_name': 'Emady',
            'email': 'new@example.com'
        })

        self.user.refresh_from_db()

        self.assertEqual(self.user.first_name, 'Pari')
        self.assertEqual(self.user.last_name, 'Emady')
        self.assertEqual(self.user.email, 'new@example.com')
        self.assertRedirects(
            response, reverse('accounts:profile')
        )

    # Allow the user's current email
    def test_same_email(self):
        response = self.client.post(self.url, {
            'email': 'test@example.com'
        })

        self.assertRedirects(
            response, reverse('accounts:profile')
        )

    # Reject duplicate email addresses
    def test_duplicate_email(self):
        User.objects.create_user(
            username='otheruser',
            email='other@example.com'
        )

        response = self.client.post(self.url, {
            'email': 'OTHER@example.com'
        })

        self.assertFormError(
            response.context['form'],
            'email',
            'This email is already registered.'
        )

        self.user.refresh_from_db()
        self.assertEqual(self.user.email, 'test@example.com')

    # Prevent unauthorized role changes
    def test_role_change(self):
        response = self.client.post(self.url, {
            'email': 'test@example.com',
            'role': User.Role.MANAGER
        })

        self.assertRedirects(
            response, reverse('accounts:profile')
        )

        self.user.refresh_from_db()
        self.assertEqual(self.user.role, User.Role.MEMBER)
        self.assertFalse(self.user.is_staff)

    # Prevent anonymous profile editing
    def test_anonymous_access(self):
        self.client.logout()

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)

        response = self.client.post(self.url, {
            'email': 'changed@example.com'
        })
        self.assertEqual(response.status_code, 302)

        self.user.refresh_from_db()
        self.assertEqual(self.user.email, 'test@example.com')
        
        
        # Verify manager permissions in Django admin
class ManagerPermissionTests(TestCase):

    def setUp(self):
        self.manager = User.objects.create_user(
            username='manager',
            password='Test123456!',
            role=User.Role.MANAGER
        )

        self.client.force_login(self.manager)

    # Allow manager access to the admin panel
    def test_manager_admin_access(self):
        response = self.client.get('/admin/')
        self.assertEqual(response.status_code, 200)

    # Prevent user management without permission
    def test_manager_cannot_manage_users(self):
        response = self.client.get('/admin/accounts/user/')
        self.assertEqual(response.status_code, 403)