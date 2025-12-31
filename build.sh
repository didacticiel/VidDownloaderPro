#!/usr/bin/env bash
# exit on error
set -o errexit

echo "--- Démarrage du processus de build ---"

# 1. Installation/Vérification des dépendances
pip install -r requirements.txt

# 2. Lancer les tests (Utilise ton fichier testing.py)
python manage.py test --settings=src.settings.testing

# 3. Collecte des fichiers statiques
python manage.py collectstatic --no-input --settings=src.settings.production

# 4. Mise à jour de la base de données
python manage.py migrate --no-input --settings=src.settings.production

# 5. Création automatique du Superuser
if [ "$DJANGO_SUPERUSER_USERNAME" ]; then
    echo "Configuration du superutilisateur..."
    python manage.py createsuperuser \
        --no-input \
        --settings=src.settings.production || echo "Le superutilisateur existe déjà."
fi

# 6. Vérification de FFmpeg (Essentiel pour VidDownloader)
if command -v ffmpeg >/dev/null 2>&1; then
    echo "FFmpeg est correctement installé."
else
    echo "ERREUR : FFmpeg n'est pas trouvé. Les conversions vidéo échoueront."
    exit 1
fi

echo "--- Démarrage de Gunicorn ---"
exec gunicorn src.wsgi:application --bind 0.0.0.0:8000