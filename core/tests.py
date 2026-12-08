from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from core.models import Announcement
from projects.models import Project

User = get_user_model()

class CoreHomeViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='someone', password='password123')
        self.active_announcement = Announcement.objects.create(
            title='Announcement',
            content='New Announcement',
            is_active=True
        )
        self.inactive_announcement = Announcement.objects.create(
            title='Inactive Announcement',
            content='Old Announcement',
            is_active=False
        )
        Project.objects.create(name='Project 1', description='Project Description', creator=self.user)

    def test_05_home_view_shows_only_active_announcements(self):
        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'New Announcement')
        self.assertNotContains(response, 'Inactive Announcement')

    def test_06_home_view_shows_projects_count_correctly(self):
        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['projects_count'], 1)

