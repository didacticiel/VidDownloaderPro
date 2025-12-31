# PATH: apps/downloader/views.py

from django.shortcuts import render, get_object_or_404
from django.views.decorators.http import require_POST
from .services import VideoDownloaderService
from .models import DownloadTask
from apps.tasks.download_tasks import process_download
import uuid

@require_POST
def analyze_url(request):
    """
    ÉTAPE 1 : RÉCEPTION & ANALYSE
    Appelée quand l'utilisateur colle son lien.
    Renvoie le tableau des formats dispo.
    """
    url = request.POST.get('url')
    try:
        # Initialisation du service yt-dlp
        service = VideoDownloaderService()
        # Extraction des métadonnées (Titre, Miniature, Formats)
        info = service.get_video_info(url)
        
        # On injecte le résultat dans le partial de sélection
        return render(request, 'partials/video_info.html', {
            'info': info,
            'url': url
        })
    except Exception as e:
        # En cas d'erreur (URL invalide, etc.), HTMX remplace la zone par l'erreur
        return render(request, 'partials/error.html', {'message': str(e)})

@require_POST
def start_download(request):
    """
    ÉTAPE 2 : MISE EN QUEUE (CELERY)
    Appelée quand l'utilisateur choisit une qualité (720p, 1080p...).
    """
    url = request.POST.get('url')
    format_id = request.POST.get('format_id')
    title = request.POST.get('title')
    
    # On génère un ID unique pour suivre cette tâche spécifique
    task_id = str(uuid.uuid4())
    
    # LOGIQUE MÉTIER : Création de la trace en base de données pour le polling
    task = DownloadTask.objects.create(
        task_id=task_id,
        url=url,
        title=title,
        quality=format_id,
        status='pending' # L'état passe à 'pending' (en attente)
    )
    
    # LOGIQUE ASYNC : On envoie le travail lourd au worker Celery
    # Cela permet de répondre immédiatement à l'utilisateur (interface fluide)
    process_download.delay(task_id)
    
    # On renvoie le partial de progression qui va démarrer le polling HTMX
    return render(request, 'partials/download_progress.html', {'task_id': task_id, 'task': task})

def check_progress(request, task_id):
    """
    ÉTAPE 3 : MISE À JOUR (POLLING)
    Appelée toutes les 2 secondes par HTMX (hx-trigger="every 2s").
    """
    # Récupère l'état actuel de la tâche mis à jour par le worker Celery
    task = get_object_or_404(DownloadTask, task_id=task_id)
    
    # Si le worker a fini le job
    if task.status == 'completed':
        # Renvoie le bouton de téléchargement final (download_ready.html)
        return render(request, 'partials/download_ready.html', {'task': task})
    
    # Si c'est encore en cours ou en échec, renvoie la barre de progression (progress_bar.html)
    return render(request, 'partials/progress_bar.html', {'task': task})