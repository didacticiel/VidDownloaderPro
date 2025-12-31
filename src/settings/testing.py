# settings/testing.py
from .base import *

DEBUG = False 
ALLOWED_HOSTS = ['testserver'] 

# Base de données ultra-rapide en mémoire pour les tests
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }
}

# Désactiver Celery : les tâches s'exécutent immédiatement (bloquant)
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

# Utiliser un hashage de mot de passe plus simple pour accélérer les tests
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.MD5PasswordHasher',
]

# Désactiver le middleware WhiteNoise pour les tests
MIDDLEWARE = [mw for mw in MIDDLEWARE if 'WhiteNoiseMiddleware' not in mw]