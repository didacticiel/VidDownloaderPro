# PATH: apps/core/views.py

from django.views.generic import TemplateView, CreateView
from django.urls import reverse_lazy
from django.contrib import messages
from .forms import ContactForm
# Assure-toi que ces imports correspondent à tes modèles de blog/portfolio
# from apps.blog.models import Post 
# from apps.portfolio.models import Project

class HomePageView(TemplateView):
    """
    LOGIQUE MÉTIER : 
    Affiche la page d'accueil avec une agrégation des contenus récents.
    """
    template_name = "core/index.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # 1. OPTIMISATION SQL : On récupère l'auteur en une seule requête (select_related)
        # context['latest_posts'] = Post.objects.filter(
        #     status='published'
        # ).select_related('author').order_by('-published_at')[:3]
        
        # 2. OPTIMISATION SQL : prefetch_related pour les relations Many-to-Many (technologies)
        # context['featured_projects'] = Project.objects.filter(
        #     is_published=True,
        #     is_featured=True
        # ).select_related('category').prefetch_related('technologies').order_by('order')[:3]
        
        return context

class AboutPageView(TemplateView):
    """Page statique présentant l'identité du projet."""
    template_name = "core/about.html"

class ContactPageView(CreateView):
    """
    LOGIQUE MÉTIER : 
    Gère l'affichage et le traitement du formulaire de contact.
    """
    template_name = "core/contact.html"
    form_class = ContactForm
    success_url = reverse_lazy('core:contact')

    def form_valid(self, form):
        # LOGIQUE TECHNIQUE : Enregistrement en base et message flash pour l'utilisateur
        form.save()
        messages.success(
            self.request, 
            "Votre message a été envoyé avec succès ! Je vous répondrai très prochainement."
        )
        return super().form_valid(form)

class ServicePageView(TemplateView):
    """Présentation des services de téléchargement et fonctionnalités."""
    template_name = "core/services.html"