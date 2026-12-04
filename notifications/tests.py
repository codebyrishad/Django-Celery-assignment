from datetime import timedelta

from django.contrib.auth.models import User
from django.utils import timezone

from rest_framework.test import APITestCase
from rest_framework import status

from .models import LoginNotification
# Create your tests here.

class LoginAPITestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='Test@12345'
        )

        self.login_url = '/api/login/'
        self.notification_url = '/api/login-notifications/'

    def test_login_with_valid_credentials(self):

        response = self.client.post(
            self.login_url,
            {
                'username': 'testuser',
                'password': 'Test@12345'
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            LoginNotification.objects.count(),
            1
        )
        self.assertIn('token', response.data)

        self.assertTrue(response.data['token'])

    def test_login_with_invalid_password(self):

        response = self.client.post(
            self.login_url,
            {
                'username': 'testuser',
                'password': 'WrongPassword'
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

        self.assertEqual(
            LoginNotification.objects.count(),
            0
        )

    def test_login_without_credentials(self):

        response = self.client.post(
            self.login_url,
            {}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_notification_scheduled_after_one_hour(self):

        before_login = timezone.now()

        self.client.post(
            self.login_url,
            {
                'username': 'testuser',
                'password': 'Test@12345'
            }
        )

        after_login = timezone.now()

        notification = LoginNotification.objects.first()

        self.assertGreaterEqual(
            notification.scheduled_at,
            before_login + timedelta(hours=1)
        )

        self.assertLessEqual(
            notification.scheduled_at,
            after_login + timedelta(hours=1)
        )

    def test_notification_list_requires_authentication(self):

        response = self.client.get(self.notification_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_user_can_retrieve_own_notifications(self):

        LoginNotification.objects.create(
            user=self.user,
            email=self.user.email,
            message='Test notification',
            scheduled_at=timezone.now() + timedelta(hours=1)
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.get(self.notification_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 1)

    def test_user_cannot_see_other_users_notifications(self):

        another_user = User.objects.create_user(
            username='anotheruser',
            email='another@example.com',
            password='Test@12345'
        )

        LoginNotification.objects.create(
            user=another_user,
            email=another_user.email,
            message='Another user notification',
            scheduled_at=timezone.now() + timedelta(hours=1)
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.get(self.notification_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(len(response.data), 0)

    def test_token_authentication(self):

    # Login and obtain token
        response = self.client.post(
            self.login_url,
            {
                'username': 'testuser',
                'password': 'Test@12345'
            }
        )

        token = response.data['token']

        # Use token to authenticate
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Token {token}'
        )

        # Access protected notification API
        response = self.client.get(self.notification_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )    