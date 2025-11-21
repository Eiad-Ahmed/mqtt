from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from device.models import Device
from device.services import remove_credentials, sync_credentials


@receiver(post_save, sender=Device)
def ensure_device_credentials(sender, instance: Device, **kwargs):
    if instance.is_active:
        sync_credentials(instance.mqtt_username, instance.mqtt_password)
    else:
        remove_credentials(instance.mqtt_username)


@receiver(post_delete, sender=Device)
def delete_device_credentials(sender, instance: Device, **kwargs):
    remove_credentials(instance.mqtt_username)

