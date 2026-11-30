from django.urls import path

from accounts.views import RegistrationView, CustomLoginView, CustomLogoutView

app_name = 'accounts'


urlpatterns = [
    path('register/', RegistrationView.as_view(), name='register'),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', CustomLogoutView.as_view(), name='logout'),
]