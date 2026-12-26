"""Django management command to train the crop recommendation ML model."""
import json
from django.conf import settings
from django.core.management.base import BaseCommand

from apps.predictions.ml.train_crop import train_crop_model
from apps.predictions.services.crop_service import clear_crop_model_cache


class Command(BaseCommand):
    help = "Train the Scikit-learn Random Forest crop recommendation model."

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
            default=300,
            help="Number of trees in the Random Forest.",
        )

    def handle(self, *args, **options):
        result = train_crop_model(
            data_path=options["data_path"],
            output_dir=options["output_dir"],
            n_estimators=options["estimators"],
        )
        clear_crop_model_cache()
        self.stdout.write(self.style.SUCCESS(json.dumps(result, indent=2)))
