from django.core.management.base import BaseCommand

from editor.models import PhotoShare, file_lifetime_label


class Command(BaseCommand):
    help = "Delete shared files older than FILE_EXPIRY_MINUTES"

    def handle(self, *args, **options):
        deleted, freed = PhotoShare.delete_expired()
        self.stdout.write(self.style.SUCCESS(
            f"Deleted {deleted} files older than {file_lifetime_label()} "
            f"({freed / (1024 * 1024):.1f} MB freed)."
        ))