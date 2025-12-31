# PATH: apps/api/urls.py

from django.urls import path
from .views import AnalyzeURLView, StartDownloadView, CheckProgressView

# LOGIQUE TECHNIQUE : Utilisé dans les templates comme {% url 'api:analyze-url' %}
app_name = 'api'

urlpatterns = [
    # Analyse de l'URL soumise par l'utilisateur
    path('analyze/', AnalyzeURLView.as_view(), name='analyze-url'),
    
    # Création de la tâche et lancement Celery
    path('download/start/', StartDownloadView.as_view(), name='start-download'),
    
    # Endpoint de polling HTMX pour la barre de progression
    path('download/progress/<str:task_id>/', CheckProgressView.as_view(), name='check-progress'),
]