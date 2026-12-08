from django import forms

from projects.models import Project, BuildLog, ProjectComponent


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'description', 'status', 'cover_image', 'tags']
        labels = {
            'name': 'Project Title',
            'description': 'Technical Overview'
        }
        help_texts = {
            'name': 'Choose a clear, unique name for your robotics build.',
        }
        error_messages = {
            'name': {
                'required': 'Please enter a name for your project.',
                'max_length': 'The project name cannot exceed 100 characters.'
            },
            'description': {
                'required': 'Please provide a brief description of what your robot does.'
            }
        }
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
            'tags': forms.CheckboxSelectMultiple(),
        }

class BuildLogForm(forms.ModelForm):
    class Meta:
        model = BuildLog
        fields = ['title', 'description', 'photo']
        labels = {
            'title': 'Log Title',
            'description': 'Build Notes'
        }
        help_texts = {
            'title': 'Short summary of what changed in this build step.'
        }
        error_messages = {
            'title': {
                'required': 'Please enter a title for the build log.'
            },
            'description': {
                'required': 'Please describe what you did or tested.'
            }
        }

class ProjectComponentForm(forms.ModelForm):
    class Meta:
        model = ProjectComponent
        fields = ['component', 'quantity']
        labels = {
            'component': 'Hardware Component',
            'quantity': 'Units Needed'
        }
        help_texts = {
            'quantity': 'Enter how many units to add to this project.'
        }
        error_messages = {
            'component': {
                'required': 'Please select a component from the list.'
            },
            'quantity': {
                'required': 'Please enter a quantity.',
                'min_value': 'Quantity must be at least 1.'
            }
        }
        widgets = {'quantity': forms.NumberInput(attrs={'min': 1}),}