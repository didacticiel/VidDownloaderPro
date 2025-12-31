import sys
import os
from pathlib import Path
from datetime import timedelta
import environ

# 0. INITIALISATION ENVIRON
env = environ.Env()
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Ajout du dossier 'apps' au PYTHONPATH (Indispensable pour tes imports propres)
sys.path.insert(0, os.path.join(BASE_DIR, 'apps'))

environ.Env.read_env(str(BASE_DIR / '.env'))

# 1. CONFIGURATION CORE
SECRET_KEY = env('SECRET_KEY', default='django-insecure-dummy-key-for-ci')
DEBUG = env.bool('DEBUG', default=False)
ALLOWED_HOSTS = env.list('ALLOWED_HOSTS', default=['localhost', '127.0.0.1'])

SITE_ID = 1
ROOT_URLCONF = 'src.urls'
WSGI_APPLICATION = 'src.wsgi.application'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# 2. APPLICATIONS
DJANGO_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites', 
    'django.contrib.sitemaps',
]

THIRD_PARTY_APPS = [
    'rest_framework',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'corsheaders',
    'django_filters',
    'django_extensions',
    'django_redis',
    'django_htmx', 
    'allauth',
    'allauth.account', 
    'allauth.socialaccount',
    'allauth.socialaccount.providers.google',
]

LOCAL_APPS = [
    'apps.core',
    'apps.users',
    'apps.downloader',  # Gestion yt-dlp
    'apps.tasks',       # Tâches Celery
    'apps.api',         # Endpoints HTMX
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

# 3. MIDDLEWARE
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  
    'django_htmx.middleware.HtmxMiddleware', 
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'allauth.account.middleware.AccountMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'django.middleware.locale.LocaleMiddleware',
]

# 4. TEMPLATES (Reste inchangé mais vérifie le chemin)
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# 5. STATICS & MEDIA (Configurés pour les téléchargements)
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Dossier spécifique pour les vidéos temporaires
DOWNLOAD_ROOT = MEDIA_ROOT / 'downloads'
if not os.path.exists(DOWNLOAD_ROOT):
    os.makedirs(DOWNLOAD_ROOT, exist_ok=True)

# 6. CELERY & REDIS
# Sur Oracle Cloud via Docker, redis est le nom du service
CELERY_BROKER_URL = env('REDIS_URL', default='redis://redis:6379/0')
CELERY_RESULT_BACKEND = env('REDIS_URL', default='redis://redis:6379/0')
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'

# LOGIQUE DE NETTOYAGE : Configuration de Celery Beat
# On programme le nettoyage des fichiers toutes les heures
CELERY_BEAT_SCHEDULE = {
    'cleanup-every-hour': {
        'task': 'cleanup_expired_downloads', # Nom défini dans apps/tasks/tasks.py
        'schedule': 3600.0, # 3600 secondes = 1 heure
    },
}

# 7. I18N
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = env('TIME_ZONE', default="Africa/Porto-Novo")
USE_I18N = True
USE_TZ = True

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'json': {
            '()': 'apps.core.logging_config.JSONFormatter',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'json',
        },
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': 'logs/viddownloader.log',
            'maxBytes': 10485760,  # 10MB
            'backupCount': 5,
            'formatter': 'json',
        },
    },
    'loggers': {
        'apps': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}