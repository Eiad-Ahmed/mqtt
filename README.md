# Docker Stack Usage

1. Copy `env.example` to `.env` and adjust secrets.
2. Build containers: `docker compose build`.
3. Start stack: `docker compose up -d`.
4. View logs: `docker compose logs -f web`.
5. Stop stack: `docker compose down`.

Services:
- `web`: Django + Gunicorn, runs migrations on boot.
- `celery-worker` & `celery-beat`: share codebase, rely on Redis broker.
- `postgres`, `redis`: persistent via named volumes.
- `mosquitto`: MQTT broker, exposes 1883 (TCP) & 9001 (WebSocket).
- `mqtt-listener`: Django management command that stays subscribed to `MQTT_TOPIC` and logs payloads.

MQTT env vars (configure in `.env`):
- `MQTT_BROKER_URL`, `MQTT_BROKER_PORT`: where to reach the Mosquitto container.
- `MQTT_TOPIC`: topic or wildcard to subscribe to (default `sensors/#`).
- `MQTT_USERNAME` / `MQTT_PASSWORD`: optional auth for Mosquitto.
- `MQTT_USE_TLS`: set to `1` if the broker requires TLS.
- `MOSQUITTO_PASSWORD_FILE`: shared path where Django writes device credentials (`/app/mosquitto/passwords.txt`).

## Device provisioning
1. In Django admin (or via the ORM) create a `Device` record.
2. The `Device` model auto-generates a `client_id`, `mqtt_username`, and strong `mqtt_password`.
3. When the record is saved, Django updates the Mosquitto password file via `mosquitto_passwd`.
4. Share the generated credentials with the device; it can now publish to the broker securely.

To revoke access, toggle `is_active` off or delete the device; the password entry is removed from the broker file automatically.

