import secrets
import string
from django.db import models


def _generate_token(prefix: str, length: int = 16) -> str:
    return f"{prefix}{secrets.token_hex(length // 2)}"


def _generate_password(length: int = 24) -> str:
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


class Device(models.Model):
    name = models.CharField(max_length=255)
    client_id = models.CharField(max_length=64, unique=True, editable=False, blank=True)
    mqtt_username = models.CharField(max_length=64, unique=True, editable=False, blank=True)
    mqtt_password = models.CharField(max_length=128, editable=False, blank=True)
    allow_publish = models.BooleanField(default=True)
    allow_subscribe = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.client_id:
            self.client_id = _generate_token('client-')
        if not self.mqtt_username:
            self.mqtt_username = _generate_token('dev-')
        if not self.mqtt_password:
            self.mqtt_password = _generate_password()
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.name} ({self.client_id})"
