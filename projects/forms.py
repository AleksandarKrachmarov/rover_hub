from django import forms

from projects.models import Project, BuildLog, ProjectComponent


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'description', 'status', 'cover_image', 'tags']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
            'tags': forms.CheckboxSelectMultiple(),
        }

class BuildLogForm(forms.ModelForm):
    class Meta:
        model = BuildLog
        fields = ['title', 'description', 'photo']

class ProjectComponentForm(forms.ModelForm):
    class Meta:
        model = ProjectComponent
        fields = ['component', 'quantity']
        widgets = {'quantity': forms.NumberInput(attrs={'min': 1}),}