"""Prediction history model mapped to the existing `predictions` table."""
from django.db import models
from apps.accounts.models import FarmerUser


class Prediction(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(
        FarmerUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column="user_id",
        related_name="predictions",
    )
    module = models.CharField(max_length=60)
    input_json = models.JSONField()
    result_json = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "predictions"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "created_at"], name="idx_predictions_user_created"),
        ]
        verbose_name = "Prediction"
        verbose_name_plural = "Predictions"

    def __str__(self) -> str:
        owner = self.user.email if self.user_id else "anonymous"
        return f"[{self.module}] #{self.id} ({owner})"

    def to_history_dict(self) -> dict:
        return {
            "id": self.id,
            "module": self.module,
            "input": self.input_json,
            "result": self.result_json,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
