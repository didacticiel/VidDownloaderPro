# PATH: apps/downloader/services.py

import yt_dlp
import logging
from typing import Dict, Optional
from django.core.validators import URLValidator
from django.core.exceptions import ValidationError

# Configuration du logger pour tracer les erreurs en production
logger = logging.getLogger(__name__)

class VideoDownloaderService:
    """
    LOGIQUE MÉTIER : 
    Cette classe encapsule toutes les interactions avec yt-dlp. 
    Elle protège ton serveur en limitant la taille et la durée des vidéos.
    """
    
    # LIMITES SÉCURITÉ : Évite la saturation du disque dur et du processeur
    MAX_FILE_SIZE = 500 * 1024 * 1024  # 500 MB maximum
    MAX_DURATION = 7200  # 2 heures maximum
    
    @staticmethod
    def detect_platform(url: str) -> str:
        """Détermine la source pour adapter l'affichage UI"""
        if 'youtube' in url or 'youtu.be' in url: return 'YouTube'
        if 'tiktok' in url: return 'TikTok'
        if 'instagram' in url: return 'Instagram'
        if 'facebook' in url: return 'Facebook'
        return 'Vidéo Générique'

    @staticmethod
    def get_video_info(url: str) -> Dict:
        """
        ÉTAPE 1 : ANALYSE
        Récupère les métadonnées sans télécharger le fichier.
        """
        
        # VALIDATION : On s'assure que l'entrée est bien une URL
        validator = URLValidator()
        try:
            validator(url)
        except ValidationError:
            raise ValueError("L'URL fournie n'est pas valide.")
        
        # CONFIGURATION YT-DLP : On demande juste les infos (download=False)
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
            'socket_timeout': 30,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # LOGIQUE : Extraction des données
                info = ydl.extract_info(url, download=False)
                
                # SÉCURITÉ MÉTIER : On rejette les lives ou les vidéos trop longues
                duration = info.get('duration', 0)
                if duration > VideoDownloaderService.MAX_DURATION:
                    raise ValueError(f"Vidéo trop longue (max {VideoDownloaderService.MAX_DURATION//60} min)")
                
                # FILTRAGE DES FORMATS : On ne garde que ce qui est utile pour l'utilisateur
                formats = []
                for f in info.get('formats', []):
                    # On récupère la taille (réelle ou approximative)
                    filesize = f.get('filesize', 0) or f.get('filesize_approx', 0)
                    
                    # On ignore les fichiers dépassant la limite de 500Mo
                    if filesize and filesize > VideoDownloaderService.MAX_FILE_SIZE:
                        continue
                    
                    # On ne garde que les formats ayant au moins de la vidéo OU de l'audio
                    if f.get('vcodec') != 'none' or f.get('acodec') != 'none':
                        formats.append({
                            'format_id': f.get('format_id'),
                            'ext': f.get('ext'),
                            'quality': f.get('format_note', f.get('height', 'Unknown')),
                            'filesize': filesize,
                            'vcodec': f.get('vcodec'),
                            'acodec': f.get('acodec'),
                            'resolution': f"{f.get('width', 0)}x{f.get('height', 0)}"
                        })
                
                # RETOUR DE DONNÉES : Propre et sécurisé pour le template Django
                return {
                    'title': info.get('title', 'Sans titre')[:200],
                    'thumbnail': info.get('thumbnail'),
                    'duration': duration,
                    'uploader': info.get('uploader', 'Inconnu'),
                    'formats': formats,
                    'platform': VideoDownloaderService.detect_platform(url),
                }
                
        except Exception as e:
            logger.error(f"Erreur d'extraction sur {url}: {str(e)}")
            raise ValueError("Impossible d'analyser cette vidéo. Vérifiez le lien.")

    @staticmethod
    def download_video(url: str, format_id: str, output_path: str, progress_callback=None) -> str:
        """
        ÉTAPE 2 : TÉLÉCHARGEMENT RÉEL
        Exécuté par un worker Celery pour ne pas bloquer le site.
        """
        
        # HOOK DE PROGRESSION : Fait le pont entre yt-dlp et ta base de données
        def progress_hook(d):
            if progress_callback and d['status'] == 'downloading':
                try:
                    # On nettoie la chaîne '%', 'MiB/s', etc., pour avoir un float (ex: 45.2)
                    percent_str = d.get('_percent_str', '0%').replace('%', '').strip()
                    progress_callback(float(percent_str))
                except Exception:
                    pass
        
        # CONFIGURATION DE TÉLÉCHARGEMENT : Précise le format choisi par l'utilisateur
        ydl_opts = {
            'format': f"{format_id}+bestaudio/best", # Tente de combiner la meilleure qualité
            'outtmpl': output_path,
            'progress_hooks': [progress_hook],
            'quiet': True,
            'no_warnings': True,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            return output_path
        except Exception as e:
            logger.error(f"Erreur de téléchargement: {str(e)}")
            raise Exception(f"Le téléchargement a échoué : {str(e)}")