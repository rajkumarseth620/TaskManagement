from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Task

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'status']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control glass-input',
                'placeholder': 'Enter task title',
                'required': 'required'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control glass-input',
                'placeholder': 'Enter task description (optional)',
                'rows': 4
            }),
            'status': forms.Select(attrs={
                'class': 'form-select glass-input'
            }),
        }

class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control glass-input',
            'placeholder': 'Enter your email'
        })
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ['username', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Style default fields
        self.fields['username'].widget.attrs.update({
            'class': 'form-control glass-input',
            'placeholder': 'Choose a username'
        })
        if 'password1' in self.fields:
            self.fields['password1'].widget.attrs.update({
                'class': 'form-control glass-input',
                'placeholder': 'Enter password'
            })
        if 'password2' in self.fields:
            self.fields['password2'].widget.attrs.update({
                'class': 'form-control glass-input',
                'placeholder': 'Confirm password'
            })

class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control glass-input',
            'placeholder': 'Enter your username'
        })
        self.fields['password'].widget.attrs.update({
            'class': 'form-control glass-input',
            'placeholder': 'Enter your password'
        })
