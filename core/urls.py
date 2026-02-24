from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from portal.views import landing_view 

urlpatterns = [
    path('', landing_view, name='landing'), 
    path('admin/', admin.site.urls),
    
    # ADD THIS LINE BELOW:
    path('i18n/', include('django.conf.urls.i18n')), 
    
    path('', include('portal.urls')), 
    path('accounts/', include('accounts.urls')),
    path('profiles/', include('profiles.urls')),
    path('history/', include('history.urls')),
    path('notifications/', include('notifications.urls')),
    path('breeds/', include('breeds.urls')),
    path('reports/', include('reports.urls')),
    path('admin-django/', admin.site.urls),
    path('recognition/', include('recognition.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)