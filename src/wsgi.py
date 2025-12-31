import os
import sys
from django.core.wsgi import get_wsgi_application

# On s'assure que le dossier racine est dans le chemin
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'src.settings.production')

# En production sur Oracle Cloud, on force souvent le mode prod
# Mais on peut aussi réutiliser ta logique de détection ici :
if os.environ.get('DJANGO_ENVIRONMENT') == 'development':
    os.environ['DJANGO_SETTINGS_MODULE'] = 'src.settings.development'

application = get_wsgi_application()