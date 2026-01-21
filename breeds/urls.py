from django.urls import path
from . import views

app_name = 'breeds'

urlpatterns = [
    # Public
    path('', views.breed_list, name='breed_list'),
    path('<int:pk>/', views.breed_detail, name='breed_detail'),

    # Admin
    path('admin/', views.admin_breed_manage, name='admin_breed_manage'),
    path('admin/add/', views.add_breed, name='add_breed'),
]
