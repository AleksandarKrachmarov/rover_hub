from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

User = get_user_model()


class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'placeholder': 'someone@example.com'}),
        help_text='Required. Please enter your email address.',
    )

    class Meta:
        model = User
        fields = ('username', 'email')
        
    def save(self, commit=True):
        user = super().save(commit=False)
        setattr(user, 'email', self.cleaned_data['email'])
        if commit:
            user.save()
        return user