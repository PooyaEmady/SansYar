from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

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
