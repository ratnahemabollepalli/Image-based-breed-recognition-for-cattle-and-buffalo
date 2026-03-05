from django import forms
from .models import Breed


class BreedForm(forms.ModelForm):
    class Meta:
        model = Breed

        fields = [
            'name',
            'category',
            'thumbnail',
            'description',
            'origin_location',
            'milk_yield',
            'video_link',
            'is_active',
        ]

        labels = {
            'name': 'Breed Name',
            'category': 'Category',
            'thumbnail': 'Thumbnail Image',
            'description': 'Description',
            'origin_location': 'Origin Location',
            'milk_yield': 'Milk Yield',
            'video_link': 'Reference Video',
            'is_active': 'Active Status',
        }

        help_texts = {
            'thumbnail': 'Upload a representative image for this breed',
            'video_link': 'Optional YouTube or external reference link',
            'milk_yield': 'Example: 15–20 L/day',
        }

        widgets = {
                'name': forms.TextInput(attrs={
                    'class': 'rounded-xl border-gray-200 w-full px-4 py-3 focus:ring-2 focus:ring-purple-400 focus:border-purple-400',
                    'placeholder': 'Breed name'
                }),

                'category': forms.Select(attrs={
                    'class': 'rounded-xl border-gray-200 w-full px-4 py-3 focus:ring-2 focus:ring-purple-400 focus:border-purple-400'
                }),

                'thumbnail': forms.ClearableFileInput(attrs={
                        'class': 'absolute inset-0 w-full h-full opacity-0 cursor-pointer'
                }),

                'description': forms.Textarea(attrs={
                    'rows': 4,
                    'class': 'rounded-xl border-gray-200 w-full px-4 py-3 focus:ring-2 focus:ring-purple-400 focus:border-purple-400',
                    'placeholder': 'Detailed breed description'
                }),

                'origin_location': forms.TextInput(attrs={
                    'class': 'rounded-xl border-gray-200 w-full px-4 py-3 focus:ring-2 focus:ring-purple-400 focus:border-purple-400',
                    'placeholder': 'Origin location'
                }),

                'milk_yield': forms.TextInput(attrs={
                    'class': 'rounded-xl border-gray-200 w-full px-4 py-3 focus:ring-2 focus:ring-purple-400 focus:border-purple-400',
                    'placeholder': 'e.g., 15–20 L/day'
                }),

                'video_link': forms.URLInput(attrs={
                    'class': 'rounded-xl border-gray-200 w-full px-4 py-3 focus:ring-2 focus:ring-purple-400 focus:border-purple-400',
                    'placeholder': 'Optional reference video link'
                }),

                'is_active': forms.CheckboxInput(attrs={
                    'class': 'h-5 w-5 rounded border-gray-300 text-purple-600 focus:ring-purple-400'
                }),
            }


    def clean_name(self):
        """
        Prevent duplicate breed names (case-insensitive).
        """
        name = self.cleaned_data.get('name')
        if Breed.objects.filter(name__iexact=name).exists():
            raise forms.ValidationError("A breed with this name already exists.")
        return name
