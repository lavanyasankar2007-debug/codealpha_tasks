from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profile, Post


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['bio', 'profile_picture', 'is_private', 'theme']


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['caption', 'image', 'audience', 'vibe']
        widgets = {
            'caption': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Share something with your universe...'
            })
        }
        labels = {
            'caption': 'Your thoughts',
            'image': 'Add a photo',
            'audience': 'Who can see this post?',
            'vibe': 'Your vibe (optional)',
        }