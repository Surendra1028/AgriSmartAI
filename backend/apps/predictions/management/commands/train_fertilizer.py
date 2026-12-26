"""Django management command to train the fertilizer NPK ML models."""
import json
from django.conf import settings
from django.core.management.base import BaseCommand

from apps.predictions.ml.train_fertilizer import train_fertilizer_model
from apps.predictions.services.fertilizer_service import clear_fertilizer_model_cache


class Command(BaseCommand):
    help = "Train the fertilizer NPK regressor and soil suitability classifier models."

    def add_arguments(self, parser):
        parser.add_argument(
            "--data-path",
            default=settings.CROP_DATASET_PATH,
            help="Path to crop_recommendation.csv dataset.",
        )
        parser.add_argument(
            "--output-dir",
            default=str(settings.ARTIFACTS_DIR),
            help="Directory where model artifacts are saved.",
        )
        parser.add_argument(
            "--estimators",
            type=int,
            default=150,
            help="Number of trees in each Random Forest model.",
        )

    def handle(self, *args, **options):
        result = train_fertilizer_model(
            data_path=options["data_path"],
            output_dir=options["output_dir"],
            n_estimators=options["estimators"],
        )
        clear_fertilizer_model_cache()
        self.stdout.write(self.style.SUCCESS(json.dumps(result, indent=2)))
