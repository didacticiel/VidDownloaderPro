# ===========================================================
# VARIABLES GLOBALES
# ===========================================================
APP_NAME = viddownloader-pro
DOCKER_COMPOSE = docker compose
PYTHON = python3
MANAGE = $(PYTHON) manage.py

# Settings par environnement
SETTINGS_DEV = src.settings.development
SETTINGS_TEST = src.settings.testing
SETTINGS_PROD = src.settings.production

.PHONY: help up down restart logs shell test migrate static clean build

help:
	@echo ""
	@echo "📘 VidDownloader Pro Makefile — Docker Edition"
	@echo ""
	@echo "COMMANDES DOCKER (Oracle Cloud) :"
	@echo "  make up          → Lance tout l'écosystème (détaché)"
	@echo "  make build       → Reconstruit les images (après modif code)"
	@echo "  make down        → Arrête tous les services"
	@echo "  make restart     → Redémarre les conteneurs"
	@echo "  make logs        → Affiche les logs en temps réel"
	@echo ""
	@echo "COMMANDES DJANGO INTERNES :"
	@echo "  make shell       → Ouvre un terminal dans le conteneur web"
	@echo "  make migrate     → Applique les migrations dans le conteneur"
	@echo "  make test        → Lance les tests dans l'env de test"
	@echo "  make static      → Collecte les statiques pour la prod"
	@echo ""

# ===========================================================
# GESTION DES CONTENEURS
# ===========================================================
up:
	@echo "🚀 Démarrage des services..."
	$(DOCKER_COMPOSE) up -d

build:
	@echo "🏗️ Reconstruction des images..."
	$(DOCKER_COMPOSE) build

down:
	@echo "🛑 Arrêt des services..."
	$(DOCKER_COMPOSE) down

restart: down up

logs:
	$(DOCKER_COMPOSE) logs -f

# ===========================================================
# COMMANDES DJANGO (Via Docker Exec)
# ===========================================================
migrate:
	@echo "🗄️ Migration de la base de données..."
	$(DOCKER_COMPOSE) exec web $(MANAGE) migrate --settings=$(SETTINGS_PROD)

shell:
	$(DOCKER_COMPOSE) exec web bash

static:
	@echo "🎨 Collecte des fichiers statiques..."
	$(DOCKER_COMPOSE) exec web $(MANAGE) collectstatic --no-input --settings=$(SETTINGS_PROD)

test:
	@echo "🧪 Exécution des tests..."
	$(DOCKER_COMPOSE) exec web $(MANAGE) test --settings=$(SETTINGS_TEST)

# ===========================================================
# NETTOYAGE
# ===========================================================
clean:
	@echo "🧹 Nettoyage profond..."
	find . -name "*.pyc" -delete
	find . -name "__pycache__" -delete
	$(DOCKER_COMPOSE) down -v # Supprime aussi les volumes (Attention !)