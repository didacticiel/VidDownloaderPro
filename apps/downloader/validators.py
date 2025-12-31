# PATH: apps/downloader/validators.py

import re
from urllib.parse import urlparse
from django.core.exceptions import ValidationError

class URLValidator:
    """
    LOGIQUE MÉTIER : 
    On ne veut pas que n'importe quelle URL soit traitée. 
    Cela protège la réputation de ton IP serveur et évite les abus.
    """
    
    # Domaines officiellement supportés par ton interface
    ALLOWED_DOMAINS = [
        'youtube.com', 'youtu.be',
        'tiktok.com',
        'instagram.com',
        'twitter.com', 'x.com',
        'facebook.com', 'fb.watch',
    ]
    
    @classmethod
    def validate(cls, url: str) -> bool:
        """
        LOGIQUE TECHNIQUE : 
        Vérifie la dangerosité et la provenance de l'URL.
        """
        try:
            parsed = urlparse(url)
            
            # 1. Sécurité Protocole : Empêche l'usage de protocoles locaux (file://, etc.)
            if parsed.scheme not in ['http', 'https']:
                raise ValidationError('Seuls HTTP et HTTPS sont autorisés')
            
            # 2. Filtrage Domaine : On nettoie le 'www.' pour comparer proprement
            domain = parsed.netloc.lower().replace('www.', '')
            if not any(allowed in domain for allowed in cls.ALLOWED_DOMAINS):
                raise ValidationError(
                    f'Domaine non supporté. Nous supportons : {", ".join(cls.ALLOWED_DOMAINS)}'
                )
            
            # 3. ANTI-HACKING : Empêche l'utilisateur d'exécuter des commandes système 
            # via des caractères spéciaux que yt-dlp pourrait mal interpréter en shell.
            dangerous_chars = [';', '|', '&', '$', '`', '\n', '\r']
            if any(char in url for char in dangerous_chars):
                raise ValidationError('L\'URL contient des caractères interdits.')
            
            return True
            
        except Exception as e:
            # On remonte l'erreur précise au template partials/error.html
            raise ValidationError(f'URL invalide : {str(e)}')
    
    @classmethod
    def sanitize(cls, url: str) -> str:
        """
        LOGIQUE MÉTIER : 
        Nettoie l'URL pour éviter les doublons en base de données 
        et protéger la vie privée (suppression des tags de tracking).
        """
        url = url.strip()
        # Ici, tu pourrais ajouter une logique de nettoyage de query params (ex: ?utm_source=...)
        return url