from django.core.management.base import BaseCommand

from editor.models import PhotoShare


class Command(BaseCommand):
    help = "Delete shared files older than 24 hours"

    def handle(self, *args, **options):
        deleted, freed = PhotoShare.delete_expired(hours=24)
        self.stdout.write(self.style.SUCCESS(
            f"Deleted {deleted} expired files ({freed / (1024 * 1024):.1f} MB freed)."
        ))