import os
from celery import Celery

# Définit les réglages par défaut pour Celery
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'src.settings.development')

app = Celery('VidDownloaderPro')

# Utilise les réglages de Django commençant par 'CELERY_'
app.config_from_object('django.conf:settings', namespace='CELERY')

# Découvre automatiquement les fichiers tasks.py dans tes applications
app.autodiscover_tasks()

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')