from django.test import TestCase
from django.urls import reverse

from components.models import Component


class ComponentsTest(TestCase):
    def setUp(self):
        self.component = Component.objects.create(
            name='Raspberry Pi 4',
            description='Raspberry Pi 4 4GB RAM',
            manufacturer='Raspberry',
            category=Component.Category.CONTROLLER,
        )

    def test_03_component_str_representation(self):
        self.assertEqual(str(self.component), 'Raspberry Pi 4 (Controller)')

    def test_04_components_list_view_loads_correctly(self):
        response = self.client.get(reverse('components:components_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Raspberry Pi 4')

