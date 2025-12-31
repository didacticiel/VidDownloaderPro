# PATH: apps/downloader/signals.py

from django.db.models.signals import post_delete
from django.dispatch import receiver
import os
from .models import DownloadTask

@receiver(post_delete, sender=DownloadTask)
def auto_delete_file_on_delete(sender, instance, **kwargs):
    """
    LOGIQUE MÉTIER : 
    Supprime physiquement le fichier du disque dur (storage) 
    lorsqu'une instance DownloadTask est supprimée de la base de données.
    """
    if instance.file_path:
        if os.path.isfile(instance.file_path.path):
            os.remove(instance.file_path.path)