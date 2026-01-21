from django import forms
from .models import Breed

class BreedForm(forms.ModelForm):
    class Meta:
        model = Breed
        fields = ['name', 'category', 'thumbnail', 'description', 'origin_location', 'milk_yield', 'video_link']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'rounded-xl border-gray-200 w-full'}),
            'name': forms.TextInput(attrs={'class': 'rounded-xl border-gray-200 w-full'}),
            # Add similar styling for other fields
        }