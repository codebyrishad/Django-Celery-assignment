from datetime import timedelta

from django.contrib.auth import authenticate
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from .models import LoginNotification
from rest_framework import generics
from .serializers import LoginNotificationSerializer
from rest_framework.authtoken.models import Token
from .tasks import send_login_notification

class LoginAPIView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        # Get login credentials
        username = request.data.get('username')
        password = request.data.get('password')

        # Validate input
        if not username or not password:
            return Response(
                {"error": "Username and password are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Authenticate user
        user = authenticate(
            request,
            username=username,
            password=password
        )

        # Check credentials
        if user is None:
            return Response(
                {"error": "Invalid username or password"},
                status=status.HTTP_401_UNAUTHORIZED
            )
        if not user.email:
            return Response(
                {"error": "Your account does not have an email address"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Calculate notification time
        token, created = Token.objects.get_or_create(user=user)
        
        scheduled_at = timezone.now() + timedelta(hours=1)

        # Prepare email message
        message = (
            f"Hello {user.username}, "
            "you successfully logged in. "
            "This is your one-hour login notification."
        )

        # Create notification record
        notification = LoginNotification.objects.create(
            user=user,
            email=user.email,
            message=message,
            scheduled_at=scheduled_at
        )
        send_login_notification.apply_async(
                args=[notification.id],
                countdown=3600
                                )

        return Response(
    {
        "message": "Login successful",
        "token": token.key,
        "notification": "Email scheduled after 1 hour"
    },
    status=status.HTTP_200_OK
)
    def test_login_without_email(self):

        user_without_email = User.objects.create_user(
            username='noemailuser',
            password='Test@12345'
        )

        response = self.client.post(
            self.login_url,
            {
                'username': 'noemailuser',
                'password': 'Test@12345'
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertEqual(
            LoginNotification.objects.filter(
                user=user_without_email
            ).count(),
            0
        )
class LoginNotificationListAPIView(generics.ListAPIView):

    serializer_class = LoginNotificationSerializer

    def get_queryset(self):
        return LoginNotification.objects.filter(
            user=self.request.user
        )