from django.urls import path
from . import views

app_name = 'profiles'

urlpatterns = [
    path('me/', views.profile_view, name='profile_view'),
    path('me/edit/', views.profile_edit, name='profile_edit'),
]