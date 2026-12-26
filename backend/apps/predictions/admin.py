from django.contrib import admin
from .models import Prediction


@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):
    list_display = ("id", "module", "user", "created_at")
    list_filter = ("module", "created_at")
    search_fields = ("user__email", "module")
    readonly_fields = ("created_at",)
    ordering = ("-created_at",)
