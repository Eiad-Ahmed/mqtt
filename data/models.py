from django.db import models

# Create your models here.
class Data(models.Model):
    device_id = models.CharField(max_length=255)
    speed = models.IntegerField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.device_id} - {self.speed} - {self.direction} - {self.timestamp}"

