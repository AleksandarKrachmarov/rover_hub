from django.db import models


class Component(models.Model):
    class Category(models.TextChoices):
        CONTROLLER = 'controller', 'Controller'
        SENSOR = 'sensor', 'Sensor'
        MOTOR = 'motor', 'Motor'
        POWER = 'power', 'Power'
        CHASSIS = 'chassis', 'Chassis'
        OTHER = 'other', 'Other'


    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    manufacturer = models.CharField(max_length=120, blank=True)
    photo = models.ImageField(upload_to='projects/components/', blank=True, null=True)
    category = models.CharField(choices=Category.choices, max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.name} ({self.get_category_display()})'
