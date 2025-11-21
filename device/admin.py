from django.contrib import admin

from device.models import Device


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ('name', 'client_id', 'mqtt_username', 'is_active', 'created_at')
    readonly_fields = ('client_id', 'mqtt_username', 'mqtt_password', 'created_at', 'updated_at')
    search_fields = ('name', 'client_id', 'mqtt_username')
    list_filter = ('is_active', 'allow_publish', 'allow_subscribe')
