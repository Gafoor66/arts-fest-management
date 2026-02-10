from django.apps import AppConfig


class KalolsavamConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'kalolsavam'
    
    def ready(self):
        """Import signal handlers when the app is ready."""
        import kalolsavam.signals
