from django.urls import path
from .views import LoginAPIView, LoginNotificationListAPIView


urlpatterns = [
    path('login/', LoginAPIView.as_view(), name='login'),

    path(
        'login-notifications/',
        LoginNotificationListAPIView.as_view(),
        name='login-notifications'
    ),
]

907856412