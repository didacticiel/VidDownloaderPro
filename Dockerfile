# --- Étape 1 : Builder ---
FROM python:3.12-slim as builder

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libpq-dev gcc curl --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# --- Étape 2 : Finale ---
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Installation des outils essentiels : libpq pour Postgres et FFmpeg pour yt-dlp
RUN apt-get update && apt-get install -y \
    libpq-dev \
    curl \
    ffmpeg \ 
    --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

# Copie des packages Python
COPY --from=builder /usr/local/lib/python3.12/site-packages/ /usr/local/lib/python3.12/site-packages/
COPY --from=builder /usr/local/bin/ /usr/local/bin/

# Copie du code
COPY . .

# Gestion des droits pour l'utilisateur non-root et le dossier média
RUN useradd -m appuser && \
    mkdir -p /app/media/downloads && \
    chown -R appuser:appuser /app

USER root
RUN chmod +x /app/build.sh
USER appuser

EXPOSE 8000

CMD ["/app/build.sh"]