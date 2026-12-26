"""Django management command to initialize disease CNN architecture and class labels."""
import json
from django.conf import settings
from django.core.management.base import BaseCommand

from apps.predictions.ml.init_disease_model import init_disease_artifacts
from apps.predictions.services.crop_disease_service import clear_disease_model_cache


class Command(BaseCommand):
    help = "Initialize disease detection CNN architecture and class JSON (preserves existing weights unless --force)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--output-dir",
            default=str(settings.ARTIFACTS_DIR),
            help="Directory where artifacts are stored.",
        )
        parser.add_argument(
            "--force",
            action="store_true",
            help="Overwrite existing disease_model.keras file if present.",
        )

    def handle(self, *args, **options):
        result = init_disease_artifacts(
            output_dir=options["output_dir"],
            force=options["force"],
        )
        clear_disease_model_cache()
        self.stdout.write(self.style.SUCCESS(json.dumps(result, indent=2)))
