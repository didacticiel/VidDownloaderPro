# PATH: apps/core/logging_config.py

import logging
import json
from datetime import datetime

class JSONFormatter(logging.Formatter):
    """
    LOGIQUE MÉTIER :
    Transforme les messages système en données structurées.
    Idéal pour tracer les erreurs de téléchargement yt-dlp.
    """
    
    def format(self, record):
        # Structure de base du log
        log_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno,
        }
        
        # LOGIQUE TECHNIQUE : Capture de la trace complète en cas de crash
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)
        
        # LOGIQUE D'EXTRACTION : Récupère les variables contextuelles envoyées via extra={}
        for key, value in record.__dict__.items():
            if key not in ['name', 'msg', 'args', 'created', 'filename', 
                          'funcName', 'levelname', 'levelno', 'lineno', 
                          'module', 'msecs', 'message', 'pathname', 'process', 
                          'processName', 'relativeCreated', 'thread', 'threadName']:
                log_data[key] = value
        
        return json.dumps(log_data)