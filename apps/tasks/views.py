# apps/tasks/views.py

from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .services import VideoDownloaderService
from .models import DownloadTask
from apps.tasks.download_tasks import process_download
import uuid

@require_POST
def analyze_url(request):
    """Etape 1 : Analyse l'URL et affiche les options (Partial HTMX)"""
    url = request.POST.get('url')
    try:
        service = VideoDownloaderService()
        info = service.get_video_info(url)
        return render(request, 'partials/video_info.html', {
            'info': info,
            'url': url
        })
    except Exception as e:
        return render(request, 'partials/error.html', {'message': str(e)})

@require_POST
def start_download(request):
    """Etape 2 : Lance la tâche Celery et affiche la barre de progression"""
    url = request.POST.get('url')
    format_id = request.POST.get('format_id')
    title = request.POST.get('title')
    
    task_id = str(uuid.uuid4())
    
    # Création de l'enregistrement en DB
    task = DownloadTask.objects.create(
        task_id=task_id,
        url=url,
        title=title,
        quality=format_id,
        status='pending'
    )
    
    # Lancement Celery
    process_download.delay(task_id)
    
    return render(request, 'partials/progress.html', {'task': task})

def check_progress(request, task_id):
    """Etape 3 : Polling HTMX pour mettre à jour la barre de progression"""
    task = get_object_or_404(DownloadTask, task_id=task_id)
    
    if task.status == 'completed':
        # On renvoie le bouton de téléchargement final
        return render(request, 'partials/download_ready.html', {'task': task})
    
    return render(request, 'partials/progress.html', {'task': task})