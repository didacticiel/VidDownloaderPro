# PATH: apps/core/middleware.py

from django.core.cache import cache
from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin

class RateLimitMiddleware(MiddlewareMixin):
    """
    LOGIQUE MÉTIER :
    Protège les endpoints API contre le spam.
    Limite : 20 requêtes par minute par adresse IP.
    """
    
    def process_request(self, request):
        # On n'applique la limite que sur les appels API/HTMX
        if request.path.startswith('/api/'):
            ip = self.get_client_ip(request)
            cache_key = f'rate_limit:{ip}'
            
            # LOGIQUE TECHNIQUE : Récupération du compteur depuis Redis
            requests = cache.get(cache_key, 0)
            
            if requests >= 20:
                # HTTP 429 : Too Many Requests
                return JsonResponse({
                    'error': 'Trop de requêtes. Veuillez patienter 1 minute.'
                }, status=429)
            
            # Incrémentation et expiration automatique après 60 secondes
            cache.set(cache_key, requests + 1, 60)
    
    @staticmethod
    def get_client_ip(request):
        """Identifie l'utilisateur même derrière un proxy (Nginx/Docker)"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip