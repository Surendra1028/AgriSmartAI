from django.contrib import admin
from .models import FarmerUser


@admin.register(FarmerUser)
class FarmerUserAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "email", "created_at")
    search_fields = ("full_name", "email")
    readonly_fields = ("password_hash", "created_at")
    ordering = ("-created_at",)
