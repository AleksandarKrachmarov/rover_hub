from django.contrib.auth.views import LogoutView
from django.urls import path

from accounts.views import RegistrationView, CustomLoginView, CreatorsListView, CreatorsDetailView

app_name = 'accounts'


urlpatterns = [
    path('register/', RegistrationView.as_view(), name='register'),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('creators/', CreatorsListView.as_view(), name='creators_list'),
    path('creators/<int:pk>/', CreatorsDetailView.as_view(), name='creator_detail'),
]