from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Device',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=255)),
                ('client_id', models.CharField(blank=True, editable=False, max_length=64, unique=True)),
                ('mqtt_username', models.CharField(blank=True, editable=False, max_length=64, unique=True)),
                ('mqtt_password', models.CharField(blank=True, editable=False, max_length=128)),
                ('allow_publish', models.BooleanField(default=True)),
                ('allow_subscribe', models.BooleanField(default=False)),
                ('is_active', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
        ),
    ]

