from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from components.models import Component
from projects.models import Project, ProjectComponent, BuildLog

User = get_user_model()

class ProjectSummaryAPITest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='someone', password='password123')
        self.project = Project.objects.create(
            name= 'Rover 1',
            description= 'Rover description',
            creator= self.user,
        )
        component = Component.objects.create(name='Brushless Motor', category=Component.Category.MOTOR)
        ProjectComponent.objects.create(project=self.project, component=component, quantity=5)
        BuildLog.objects.create(
            project=self.project,
            author=self.user,
            title='Added Wheels',
            description='Added 4 Wheels'
        )

    def test_01_project_summary_API_denies_anonymous_user(self):
        url = reverse('api:project_summary', kwargs={'pk': self.project.pk})
        response = self.client.get(url)
        self.assertIn(response.status_code, (401, 403))

    def test_02_project_summary_API_returns_summary(self):
        self.client.force_login(self.user)
        url = reverse('api:project_summary', kwargs={'pk': self.project.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['name'], 'Rover 1')


