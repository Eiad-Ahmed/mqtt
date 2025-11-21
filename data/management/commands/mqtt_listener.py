import json
import logging
import ssl
import sys
from typing import Any, Dict

import paho.mqtt.client as mqtt
from django.conf import settings
from django.core.management.base import BaseCommand

from data.models import Data

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Long-running consumer that subscribes to Mosquitto and stores payloads in the Data model."

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            '--topic',
            dest='topic',
            default=None,
            help='Override the MQTT topic pattern (defaults to MQTT_TOPIC env).',
        )

    def handle(self, *args: Any, **options: Any) -> None:
        cfg = getattr(settings, 'MQTT_SETTINGS', {})
        topic = options.get('topic') or cfg.get('TOPIC', 'sensors/#')

        self.stdout.write(self.style.SUCCESS(f"Listening for MQTT payloads on '{topic}'"))

        client = mqtt.Client(
            client_id=cfg.get('CLIENT_ID') or None,
            clean_session=True,
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        )

        username = cfg.get('USERNAME')
        password = cfg.get('PASSWORD')
        if username:
            client.username_pw_set(username=username, password=password or None)

        if cfg.get('USE_TLS'):
            client.tls_set(cert_reqs=ssl.CERT_REQUIRED)
            client.tls_insecure_set(False)

        client.on_connect = self._on_connect(topic)
        client.on_message = self._on_message
        client.on_disconnect = self._on_disconnect

        try:
            client.connect(
                host=cfg.get('HOST', 'mosquitto'),
                port=int(cfg.get('PORT', 1883)),
                keepalive=int(cfg.get('KEEPALIVE', 60)),
            )
            client.loop_forever()
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING('MQTT listener interrupted by user'))
        except Exception:  # pragma: no cover
            logger.exception('MQTT listener crashed')
            raise SystemExit(1) from None

    @staticmethod
    def _on_connect(topic: str):
        def handler(client: mqtt.Client, _userdata, _flags, reason_code, _properties=None):
            if reason_code.is_failure:
                logger.error('MQTT connect failed: %s', reason_code)
                return

            logger.info('Connected to broker, subscribing to %s', topic)
            client.subscribe(topic)

        return handler

    @staticmethod
    def _on_disconnect(_client: mqtt.Client, _userdata, _disconnect_flags, reason_code, _properties=None):
        if hasattr(reason_code, 'is_failure'):
            failed = reason_code.is_failure
        else:
            failed = bool(reason_code)

        if failed:
            logger.warning('Unexpected MQTT disconnect: %s', reason_code)
        else:
            logger.info('MQTT client disconnected cleanly')

    @staticmethod
    def _on_message(_client: mqtt.Client, _userdata, message: mqtt.MQTTMessage):
        payload = message.payload.decode('utf-8', errors='replace')
        logger.debug('MQTT message on %s: %s', message.topic, payload)

        try:
            parsed = Command._parse_payload(payload)
        except ValueError as exc:
            logger.warning('Skipping invalid payload: %s', exc)
            return

        Data.objects.create(**parsed)
        sys.stdout.write(f"[MQTT] stored reading for {parsed['device_id']} (topic={message.topic})\n")

    @staticmethod
    def _parse_payload(payload: str) -> Dict[str, Any]:
        """
        Expected payload format (JSON):
            {
              "device_id": "truck-1",
              "speed": 55,
              "direction": 180
            }
        """
        try:
            data = json.loads(payload)
        except json.JSONDecodeError as exc:
            raise ValueError(f'payload is not valid JSON: {exc}') from exc

        missing = [field for field in ('device_id', 'speed', 'direction') if field not in data]
        if missing:
            raise ValueError(f'missing fields: {", ".join(missing)}')

        try:
            return {
                'device_id': str(data['device_id']),
                'speed': int(data['speed']),
                'direction': int(data['direction']),
            }
        except (TypeError, ValueError) as exc:
            raise ValueError(f'invalid field types: {exc}') from exc

