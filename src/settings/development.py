# settings/development.py

from .base import *
from urllib.parse import urlparse 

# =========================================================================
# 1. PARAMÈTRES DE DÉVELOPPEMENT
# =========================================================================
DEBUG = True

# Hôtes autorisés : IP locale et domaine de dev
ALLOWED_HOSTS = env.list('ALLOWED_HOSTS', default=['localhost', '127.0.0.1', '0.0.0.0'])

# Autoriser toutes les origines CORS en dev pour tester HTMX/API facilement
CORS_ALLOW_ALL_ORIGINS = True

# --- AJUSTEMENTS DE LA BASE DE DONNÉES ---
# En dev, on utilise souvent SQLite ou une DB locale sans SSL
if 'sqlite' in DATABASES['default']['ENGINE']:
    DATABASES['default']['OPTIONS'] = {} # SQLite ne supporte pas sslmode

# Cookies moins restrictifs pour le développement local (HTTP)
SESSION_COOKIE_SECURE = False 
CSRF_COOKIE_SECURE = False
JWT_COOKIE_SECURE = False

# =========================================================================
# 2. DEBUG TOOLBAR
# =========================================================================
INSTALLED_APPS += ['debug_toolbar']
MIDDLEWARE = ['debug_toolbar.middleware.DebugToolbarMiddleware'] + MIDDLEWARE
INTERNAL_IPS = ['127.0.0.1']

# Celery en mode synchrone pour faciliter le debug (Optionnel)
# CELERY_TASK_ALWAYS_EAGER = True