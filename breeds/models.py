from django.db import models

class Breed(models.Model):
    CATEGORY_CHOICES = (
        ('Cattle', 'Cattle'),
        ('Buffalo', 'Buffalo'),
    )

    name = models.CharField(max_length=100, unique=True) 
    category = models.CharField(max_length=10, choices=CATEGORY_CHOICES) 
    thumbnail = models.ImageField(upload_to='breeds/thumbnails/') 
    description = models.TextField() 
    origin_location = models.CharField(max_length=150) 
    milk_yield = models.CharField(
    max_length=50,
    help_text="e.g., 15-20 L/day"
    )
    video_link = models.URLField(blank=True, null=True) 
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name