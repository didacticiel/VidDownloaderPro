# PATH: apps/downloader/models.py

import uuid
from django.db import models
from django.utils import timezone
from datetime import timedelta

class DownloadTask(models.Model):
    """
    LOGIQUE MÉTIER :
    Représente le cycle de vie d'un téléchargement. 
    Sert de pont de communication entre Django et Celery.
    """
    
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('processing', 'En cours'),
        ('completed', 'Terminé'),
        ('failed', 'Échec'),
    ]
    
    # IDENTIFIANT UNIQUE : Utilisé dans les URLs pour le polling HTMX
    task_id = models.UUIDField(unique=True, default=uuid.uuid4, editable=False)
    
    # PARAMÈTRES DE LA VIDÉO
    url = models.URLField(max_length=1000)
    platform = models.CharField(max_length=50, blank=True) 
    format_type = models.CharField(max_length=20, default='video') 
    quality = models.CharField(max_length=50, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # MÉTADONNÉES (Extraites par yt-dlp lors de l'analyse)
    title = models.CharField(max_length=500, blank=True)
    thumbnail = models.URLField(max_length=1000, blank=True)
    duration = models.IntegerField(null=True, help_text="Durée en secondes")
    file_size = models.BigIntegerField(null=True, help_text="Taille en octets")
    
    # SUIVI TECHNIQUE
    # file_path : Stocke le chemin relatif vers media/downloads/
    file_path = models.FileField(upload_to='downloads/', null=True, blank=True)
    progress = models.IntegerField(default=0) # Mis à jour par le hook de progression
    error_message = models.TextField(blank=True)
    
    # DATES ET EXPIRATION
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        ordering = ['-created_at']
        # LOGIQUE TECHNIQUE : Indexation pour booster les performances sur Oracle Cloud
        indexes = [
            models.Index(fields=['task_id']), # Accélère le polling
            models.Index(fields=['status', 'created_at']), # Accélère le script de nettoyage
        ]

    def save(self, *args, **kwargs):
        """
        LOGIQUE MÉTIER : 
        Par défaut, un lien est valide 24h. 
        Le worker peut écraser cette valeur à 1h après succès.
        """
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(hours=24)
        super().save(*args, **kwargs)

    @property
    def is_expired(self):
        """Vérifie si le fichier doit être supprimé du serveur."""
        return timezone.now() > self.expires_at

    def __str__(self):
        return f"{self.title or self.task_id} ({self.get_status_display()})"