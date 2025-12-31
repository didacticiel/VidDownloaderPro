from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Administration
    path('admin/', admin.site.get_urls() if hasattr(admin.site, 'get_urls') else admin.site.urls),
    
    # Authentification Allauth (Google login, etc.)
    path('accounts/', include('allauth.urls')),
    
    # Tes applications
    path('', include('apps.core.urls')),      # Accueil, FAQ, SEO
    path('api/v1/', include('apps.api.urls')), # Endpoints HTMX
]

# Gestion du Debug Toolbar et des fichiers Media en développement
if settings.DEBUG:
    import debug_toolbar
    urlpatterns += [path('__debug__/', include(debug_toolbar.urls))]
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)