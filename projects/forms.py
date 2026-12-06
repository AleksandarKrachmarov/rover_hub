from django import forms

from projects.models import Project, BuildLog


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