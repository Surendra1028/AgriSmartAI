"""Django management command to train the leaf disease CNN model."""
import json
from django.conf import settings
from django.core.management.base import BaseCommand

from apps.predictions.ml.train_disease import train_disease_model
from apps.predictions.services.crop_disease_service import clear_disease_model_cache


class Command(BaseCommand):
    help = "Train the MobileNetV2 CNN model for plant leaf disease detection."

    def add_arguments(self, parser):
        parser.add_argument(
            "--data-dir",
            required=True,
            help="Path to directory containing class subdirectories of leaf images.",
        )
        parser.add_argument("--epochs", type=int, default=8)
        parser.add_argument("--batch-size", type=int, default=32)
        parser.add_argument("--image-size", type=int, default=224)
        parser.add_argument(
            "--output-dir",
            default=str(settings.ARTIFACTS_DIR),
            help="Directory where disease_model.keras and disease_classes.json are saved.",
        )

    def handle(self, *args, **options):
        result = train_disease_model(
            data_dir=options["data_dir"],
            epochs=options["epochs"],
            batch_size=options["batch_size"],
            image_size=options["image_size"],
            output_dir=options["output_dir"],
        )
        clear_disease_model_cache()
        self.stdout.write(self.style.SUCCESS(json.dumps(result, indent=2)))
