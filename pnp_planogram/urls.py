"""
URL configuration for pnp_planogram project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from scraper import views
from scraper.views import home_view, source_view, media_directory_explorer

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_view, name='home'),             # <-- Route for Dashboard
    path('source/', source_view, name='source'),   # <-- Route for Bulk Sourcing Input
    path('api/', include('scraper.urls')), 
    path('games.html', views.games_view, name='games'),
    path('supermario.html', views.mario_view, name='supermario'),
]

if settings.DEBUG:
    # Explicitly catch index paths for directory rendering before static file mapping rules
    urlpatterns += [
        path('media/', media_directory_explorer, name='media_root_explorer'),
        path('media/<path:subfolder>/', media_directory_explorer, name='media_subfolder_explorer'),

    ]
    # Default file stream pipeline delivery for specific media files
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)