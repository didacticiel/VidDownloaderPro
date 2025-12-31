# PATH: apps/tasks/download_tasks.py

from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from apps.downloader.models import DownloadTask 
from apps.downloader.services import VideoDownloaderService
from django.conf import settings
import os

@shared_task(bind=True, max_retries=2)
def process_download(self, task_id: str):
    """
    LOGIQUE MÉTIER :
    Cette tâche s'exécute en arrière-plan. Elle télécharge le fichier,
    met à jour la barre de progression en temps réel et définit
    une date d'expiration pour le nettoyage automatique.
    """
    try:
        # Initialisation : On récupère la tâche créée par la vue
        task = DownloadTask.objects.get(task_id=task_id)
        task.status = 'processing'
        task.save(update_fields=['status'])
        
        # 1. PRÉPARATION DU RÉPERTOIRE :
        # On stocke dans media/downloads/ pour que Django puisse servir le fichier
        download_dir = os.path.join(settings.MEDIA_ROOT, 'downloads')
        if not os.path.exists(download_dir):
            os.makedirs(download_dir, exist_ok=True)
            
        # On définit le nom du fichier basé sur l'ID unique (sécurité contre les doublons)
        output_tmpl = os.path.join(download_dir, f"{task_id}.%(ext)s")
        
        # 2. CALLBACK DE PROGRESSION :
        # Cette fonction est appelée par yt-dlp à chaque paquet téléchargé
        def update_progress(percent):
            # LOGIQUE TECHNIQUE : On met à jour la DB uniquement si nécessaire
            task.progress = int(percent)
            task.save(update_fields=['progress'])
        
        # 3. EXÉCUTION :
        # On appelle notre service spécialisé VideoDownloaderService
        service = VideoDownloaderService()
        final_file_path = service.download_video(
            url=task.url,
            format_id=task.quality,
            output_path=output_tmpl,
            progress_callback=update_progress
        )
        
        # 4. FINALISATION :
        # On transforme le chemin absolu en chemin relatif pour le FileField de Django
        relative_path = os.path.relpath(final_file_path, settings.MEDIA_ROOT)
        
        task.status = 'completed'
        task.file_path = relative_path
        task.progress = 100
        # On définit l'expiration à +1 heure (Politique de rétention)
        task.expires_at = timezone.now() + timedelta(hours=1)
        task.save()
        
        return f"Succès : {task.title}"

    except Exception as e:
        # GESTION DES ERREURS : On informe l'utilisateur via le champ error_message
        try:
            task = DownloadTask.objects.get(task_id=task_id)
            task.status = 'failed'
            task.error_message = str(e)
            task.save()
        except:
            pass
        # Retry automatique si c'est une erreur réseau temporaire
        raise self.retry(exc=e, countdown=30)