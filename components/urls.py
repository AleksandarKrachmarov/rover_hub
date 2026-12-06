from django.urls import path

from components.views import ComponentsListView

app_name = 'components'

urlpatterns = [
    path('', ComponentsListView.as_view(), name='components_list'),
]