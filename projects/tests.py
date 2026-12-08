from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse

from components.models import Component
from projects.models import Project, BuildLog, Tag, ProjectComponent

User = get_user_model()

class ProjectsAndPermissionsTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username='owner_bot', password='password123')
        self.other_user = User.objects.create_user(username='other_bot', password='password123')
        self.moderator = User.objects.create_user(username='mod_bot', password='password123')

        roboticists_group, _ = Group.objects.get_or_create(name='Roboticists')
        moderators_group, _ = Group.objects.get_or_create(name='Moderators')

        self.owner.groups.add(roboticists_group)
        self.other_user.groups.add(roboticists_group)
        self.moderator.groups.add(moderators_group)

        project_ct = ContentType.objects.get_for_model(Project)
        buildlog_ct = ContentType.objects.get_for_model(BuildLog)

        moderators_group.permissions.add(
            Permission.objects.get(codename='delete_project', content_type=project_ct),
            Permission.objects.get(codename='delete_buildlog', content_type=buildlog_ct),
        )

        self.tag = Tag.objects.create(name='Rover', slug='rover')
        self.component = Component.objects.create(name='LiDAR', category=Component.Category.SENSOR)
        self.project = Project.objects.create(
            name='Rover 1',
            description='Mapping rover',
            creator=self.owner,
        )
        self.project.tags.add(self.tag)
        self.build_log = BuildLog.objects.create(
            project=self.project,
            author=self.owner,
            title='LiDAR Mount',
            description='3D printed top plate',
        )

    def test_07_project_list_and_search_filter(self):
        Project.objects.create(name='Arm Bot', description='Robotic arm', creator=self.other_user)

        url = reverse('projects:projects_list')
        response = self.client.get(url, {'search': 'Rover'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Rover 1')
        self.assertNotContains(response, 'Arm Bot')

    def test_08_project_detail_and_build_log_detail_load(self):
        proj_res = self.client.get(reverse('projects:project_detail', kwargs={'pk': self.project.pk}))
        log_res = self.client.get(reverse('projects:build_log_detail', kwargs={'pk': self.build_log.pk}))

        self.assertEqual(proj_res.status_code, 200)
        self.assertContains(proj_res, 'LiDAR Mount')
        self.assertEqual(log_res.status_code, 200)
        self.assertContains(log_res, '3D printed top plate')

    def test_09_anonymous_user_redirected_on_create_project(self):
        url = reverse('projects:project_create')
        response = self.client.post(url, {'name': 'Ghost Bot', 'description': 'Test'})

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Project.objects.count(), 1)

    def test_10_owner_can_add_component_and_quantities_merge(self):
        self.client.force_login(self.owner)
        url = reverse('projects:project_component_add', kwargs={'project_pk': self.project.pk})

        self.client.post(url, {'component': self.component.pk, 'quantity': 2})
        self.client.post(url, {'component': self.component.pk, 'quantity': 3})

        pc = ProjectComponent.objects.get(project=self.project, component=self.component)
        self.assertEqual(pc.quantity, 5)

    def test_11_other_roboticist_cannot_edit_or_delete_foreign_project(self):
        self.client.force_login(self.other_user)
        edit_url = reverse('projects:project_update', kwargs={'pk': self.project.pk})
        delete_url = reverse('projects:project_delete', kwargs={'pk': self.project.pk})

        self.assertEqual(self.client.get(edit_url).status_code, 403)
        self.assertEqual(self.client.post(delete_url).status_code, 403)
        self.assertTrue(Project.objects.filter(pk=self.project.pk).exists())

    def test_12_owner_can_delete_own_project(self):
        self.client.force_login(self.owner)
        url = reverse('projects:project_delete', kwargs={'pk': self.project.pk})
        response = self.client.post(url)

        self.assertEqual(response.status_code, 302)
        self.assertFalse(Project.objects.filter(pk=self.project.pk).exists())

    def test_13_moderator_can_delete_foreign_project(self):
        self.client.force_login(self.moderator)
        url = reverse('projects:project_delete', kwargs={'pk': self.project.pk})
        response = self.client.post(url)

        self.assertEqual(response.status_code, 302)
        self.assertFalse(Project.objects.filter(pk=self.project.pk).exists())

    def test_14_moderator_cannot_edit_foreign_project(self):
        self.client.force_login(self.moderator)
        edit_url = reverse('projects:project_update', kwargs={'pk': self.project.pk})
        response = self.client.get(edit_url)

        self.assertEqual(response.status_code, 403)

    def test_15_moderator_can_delete_foreign_build_log_but_other_user_cannot(self):
        url = reverse('projects:build_log_delete', kwargs={'pk': self.build_log.pk})

        self.client.force_login(self.other_user)
        self.assertEqual(self.client.post(url).status_code, 403)
        self.assertTrue(BuildLog.objects.filter(pk=self.build_log.pk).exists())

        self.client.force_login(self.moderator)
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(BuildLog.objects.filter(pk=self.build_log.pk).exists())
