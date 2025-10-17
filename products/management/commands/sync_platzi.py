from services.platzi_api import PlatziAPI
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = "Sync products from Platzi Fake Store API"

    def handle(self, *args, **options):
        self.stdout.write("Starting Platzi products sync...")
        synced_count = PlatziAPI.sync_products()
        self.stdout.write(
            self.style.SUCCESS(f"Successfully synced {synced_count} products from Platzi API")
        )
