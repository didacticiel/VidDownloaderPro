# settings/production.py
from .base import *

# =========================================================================
# 1. SÉCURITÉ & HÔTES
# =========================================================================
DEBUG = False
ALLOWED_HOSTS = env.list('ALLOWED_HOSTS') # Doit contenir ton IP Oracle ou ton futur domaine

# CORS restrictif : seulement ton domaine
CORS_ALLOWED_ORIGINS = env.list('CORS_ALLOWED_ORIGINS', default=[])
CORS_ALLOW_ALL_ORIGINS = False 

# =========================================================================
# 2. SESSIONS & COOKIES (HTTPS REQUIS)
# =========================================================================
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
CSRF_COOKIE_SAMESITE = "Lax" 

# Sécurité JWT en production
JWT_COOKIE_SECURE = True
JWT_COOKIE_SAMESITE = "Lax"

# Trusted Origins pour CSRF (nécessaire pour Django 4+)
CSRF_TRUSTED_ORIGINS = [f"https://{host}" for host in ALLOWED_HOSTS]

# =========================================================================
# 3. SÉCURITÉ HTTPS & HSTS
# =========================================================================
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# =========================================================================
# 4. CACHE REDIS & EMAIL
# =========================================================================
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': env('REDIS_URL', default='redis://redis:6379/1'),
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}

EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'

# Nettoyage des outils de dev
PRODUCTION_APPS_EXCLUDE = ['debug_toolbar', 'django_extensions']
INSTALLED_APPS = [app for app in INSTALLED_APPS if app not in PRODUCTION_APPS_EXCLUDE]