# PATH: apps/api/views.py

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import render
from apps.downloader.services import VideoDownloaderService
from apps.downloader.models import DownloadTask
from apps.tasks.download_tasks import process_download

class AnalyzeURLView(APIView):
    """
    LOGIQUE MÉTIER : 
    Reçoit l'URL brute, l'analyse via le service VideoDownloaderService 
    et renvoie le fragment HTML (video_info.html) pour le choix des formats.
    """
    
    def post(self, request):
        url = request.data.get('url')
        
        if not url:
            return render(request, 'partials/error.html', {
                'error': 'Veuillez entrer une URL valide (Youtube, TikTok, etc.)'
            })
        
        try:
            service = VideoDownloaderService()
            # Extraction des métadonnées (titre, formats, miniature)
            info = service.get_video_info(url)
            
            # LOGIQUE HTMX : Renvoie la carte de sélection des formats
            return render(request, 'partials/video_info.html', {
                'info': info,
                'url': url
            })
        except Exception as e:
            # En cas d'erreur de yt-dlp ou lien non supporté
            return render(request, 'partials/error.html', {'error': str(e)})

class StartDownloadView(APIView):
    """
    LOGIQUE MÉTIER : 
    Initialise la tâche en base de données et déclenche Celery.
    Renvoie immédiatement le fragment de progression initial.
    """
    
    def post(self, request):
        url = request.data.get('url')
        format_id = request.data.get('format_id')
        format_type = request.data.get('format_type', 'video')
        
        # LOGIQUE TECHNIQUE : Création de l'enregistrement dans la base Oracle
        task = DownloadTask.objects.create(
            url=url,
            quality=format_id,
            format_type=format_type,
            status='pending',
            progress=0
        )
        
        # LOGIQUE ASYNC : On délègue le travail lourd au worker Celery
        process_download.delay(str(task.task_id))
        
        # LOGIQUE HTMX : Renvoie le partial 'progress.html' (votre version avec loading ring)
        # Ce fragment contient le hx-trigger qui lancera le polling vers CheckProgressView
        return render(request, 'partials/progress.html', {
            'task': task
        })

class CheckProgressView(APIView):
    """
    LOGIQUE MÉTIER : 
    Endpoint appelé en polling (toutes les 2s) par HTMX.
    Renvoie le fragment de progression mis à jour avec le bouton de téléchargement final.
    """
    
    def get(self, request, task_id):
        try:
            # Récupération de l'état actuel de la tâche mis à jour par le worker
            task = DownloadTask.objects.get(task_id=task_id)
            
            # LOGIQUE HTMX : Renvoie le partial de progression.
            # Si task.status == 'completed', ce template affichera le bouton de succès.
            return render(request, 'partials/progress.html', {
                'task': task
            })
        except DownloadTask.DoesNotExist:
            return render(request, 'partials/error.html', {
                'error': 'La session de téléchargement a expiré ou est introuvable.'
            })