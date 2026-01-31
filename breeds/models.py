from django.db import models


class Breed(models.Model):
    CATEGORY_CHOICES = (
        ('Cattle', 'Cattle'),
        ('Buffalo', 'Buffalo'),
    )

    name = models.CharField(
        max_length=100,
        unique=True
    )

    category = models.CharField(
        max_length=10,
        choices=CATEGORY_CHOICES,
        default='Cattle'
    )

    thumbnail = models.ImageField(
        upload_to='breeds/thumbnails/',
        blank=True,
        null=True,
        help_text="Optional thumbnail image for dashboard display"
    )

    description = models.TextField()

    origin_location = models.CharField(
        max_length=150
    )

    milk_yield = models.CharField(
        max_length=50,
        help_text="e.g., 15–20 L/day"
    )

    video_link = models.URLField(
        blank=True,
        null=True,
        help_text="Optional YouTube or reference video link"
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['name']
        verbose_name = "Breed"
        verbose_name_plural = "Breeds"

    def __str__(self):
        return self.name

    @property
    def thumbnail_url(self):
        """
        Safe accessor for templates.
        Never raises ValueError.
        """
        if self.thumbnail:
            return self.thumbnail.url
        return "https://via.placeholder.com/60"
