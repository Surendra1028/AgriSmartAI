"""Farmer user model mapped to the existing `users` table."""
from django.db import models


class FarmerUser(models.Model):
    id = models.BigAutoField(primary_key=True)
    full_name = models.CharField(max_length=120)
    email = models.CharField(max_length=190, unique=True)
    password_hash = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "users"
        ordering = ["-created_at"]
        verbose_name = "Farmer User"
        verbose_name_plural = "Farmer Users"

    def __str__(self) -> str:
        return f"{self.full_name} <{self.email}>"

    @property
    def is_authenticated(self) -> bool:
        return True

    @property
    def is_anonymous(self) -> bool:
        return False

    def to_public_dict(self) -> dict:
        return {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
