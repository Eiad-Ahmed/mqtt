import logging
import subprocess
from pathlib import Path

from django.conf import settings

logger = logging.getLogger(__name__)


def _password_file() -> Path:
    if not getattr(settings, 'MOSQUITTO_PASSWORD_FILE', None):
        raise ValueError('MOSQUITTO_PASSWORD_FILE is not configured')
    return Path(settings.MOSQUITTO_PASSWORD_FILE)


def sync_credentials(username: str, password: str) -> None:
    """
    Create or update Mosquitto credentials for the provided username.
    """
    password_file = _password_file()
    password_file.parent.mkdir(parents=True, exist_ok=True)
    if not password_file.exists():
        password_file.touch(mode=0o600, exist_ok=True)

    logger.info('Syncing Mosquitto credentials for %s', username)
    proc = subprocess.run(
        ['mosquitto_passwd', '-b', str(password_file), username, password],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        logger.error('mosquitto_passwd failed: %s', proc.stderr.strip())
        raise RuntimeError(f'Failed to sync credentials for {username}')


def remove_credentials(username: str) -> None:
    """
    Remove Mosquitto credentials for the provided username.
    """
    try:
        password_file = _password_file()
    except ValueError:
        return

    if not password_file.exists():
        return

    logger.info('Removing Mosquitto credentials for %s', username)
    proc = subprocess.run(
        ['mosquitto_passwd', '-D', str(password_file), username],
        capture_output=True,
        text=True,
    )
    if proc.returncode not in (0, 1):
        logger.error('Failed to delete credentials: %s', proc.stderr.strip())
        raise RuntimeError(f'Failed to delete credentials for {username}')

