from django import forms
from .models import UserProfile
class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = [
            'language',
            'profile_picture',
            'first_name',
            'last_name',
            'date_of_birth',
            'country',
            'home_town',
            'address',
            'phone_number',
            'bio'
        ]
        widgets = {
            'date_of_birth': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'profile_picture': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image*',
            }),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['profile_picture'].widget.attrs.update({
            'id': 'profile-picture-input',
            'accept': 'image/*'
        })