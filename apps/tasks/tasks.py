# PATH: apps/tasks/tasks.py

from celery import shared_task
from django.utils import timezone
from apps.downloader.models import DownloadTask
import os
import logging

logger = logging.getLogger(__name__)

@shared_task(name="cleanup_expired_downloads")
def cleanup_expired_downloads():
    """
    LOGIQUE MÉTIER :
    Scanne la base de données pour trouver les téléchargements de plus d'une heure.
    Supprime le fichier physique ET l'entrée en base de données.
    """
    now = timezone.now()
    # On filtre tout ce qui a dépassé la date d'expiration
    expired_tasks = DownloadTask.objects.filter(expires_at__lt=now)
    
    count = 0
    for task in expired_tasks:
        # LOGIQUE TECHNIQUE : Suppression du fichier sur le disque
        if task.file_path and os.path.exists(task.file_path.path):
            try:
                os.remove(task.file_path.path)
                count += 1
            except Exception as e:
                logger.error(f"Erreur suppression fichier {task.task_id}: {e}")
        
        # Suppression de l'entrée en DB pour rester "Lean"
        task.delete()
        
    return f"{count} fichiers expirés ont été nettoyés."