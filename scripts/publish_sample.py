#!/usr/bin/env python
"""
Simple helper to publish a payload to the Mosquitto broker used by the Django stack.

Example (send a single reading):
    python scripts/publish_sample.py --host 203.0.113.10 --device truck-5 --speed 45 --direction 270

Example (loop forever every 5 seconds):
    python scripts/publish_sample.py --loop --interval 5
"""

import argparse
import json
import random
import sys
import time

import paho.mqtt.client as mqtt


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Publish data readings to the MQTT broker.")
    parser.add_argument("--host", default="localhost", help="Broker hostname or IP (default: localhost)")
    parser.add_argument("--port", type=int, default=1883, help="Broker port (default: 1883)")
    parser.add_argument("--topic", default="sensors/readings", help="Topic to publish to (default: sensors/readings)")
    parser.add_argument("--username", default=None, help="MQTT username")
    parser.add_argument("--password", default=None, help="MQTT password")
    parser.add_argument("--device", default="truck-1", help="Device ID to include in the payload")
    parser.add_argument("--speed", type=int, default=None, help="Speed value (random 0-120 if omitted)")
    parser.add_argument("--direction", type=int, default=None, help="Direction degrees (random 0-359 if omitted)")
    parser.add_argument("--loop", action="store_true", help="Continuously publish messages instead of a single payload")
    parser.add_argument("--interval", type=float, default=2.0, help="Seconds between messages when --loop is enabled")
    return parser


def main() -> int:
    args = build_parser().parse_args()

    client = mqtt.Client()
    if args.username:
        client.username_pw_set(args.username, args.password)

    print(f"Connecting to MQTT broker {args.host}:{args.port} ...")
    client.connect(args.host, args.port, keepalive=60)

    def build_payload() -> dict:
        speed = args.speed if args.speed is not None else random.randint(0, 120)
        direction = args.direction if args.direction is not None else random.randint(0, 359)
        return {
            "device_id": args.device,
            "speed": speed,
        }

    def publish_once():
        payload = build_payload()
        client.publish(args.topic, json.dumps(payload), qos=1)
        print(f"Published to {args.topic}: {payload}")

    publish_once()
    if not args.loop:
        client.disconnect()
        return 0

    print(f"Entering loop; sending every {args.interval}s. Press Ctrl+C to stop.")
    try:
        while True:
            time.sleep(args.interval)
            publish_once()
    except KeyboardInterrupt:
        print("Stopped.")

    client.disconnect()
    return 0


if __name__ == "__main__":
    sys.exit(main())

