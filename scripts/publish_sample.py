#!/usr/bin/env python
"""
MQTT publisher script to send payloads to an MQTT broker (with or without TLS)

Example (plain MQTT):
    python publish_sample.py --host 51.112.195.255 --port 1883 --device truck-5

Example (TLS secure MQTT):
    python publish_sample.py --host 51.112.195.255 --port 8883 --tls --device truck-5
"""

import argparse
import json
import random
import sys
import time
import ssl
import paho.mqtt.client as mqtt


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Publish sample MQTT data.")
    parser.add_argument("--host", default="localhost", help="Broker hostname/IP")
    parser.add_argument("--port", type=int, default=1883, help="Broker port")
    parser.add_argument("--topic", default="sensors/readings", help="MQTT topic")
    parser.add_argument("--username", default=None, help="MQTT username")
    parser.add_argument("--password", default=None, help="MQTT password")
    parser.add_argument("--tls", action="store_true", help="Enable TLS/SSL connection")
    parser.add_argument("--device", default="truck-1", help="Device ID")
    parser.add_argument("--speed", type=int, default=None)
    parser.add_argument("--loop", action="store_true", help="Continuous publishing mode")
    parser.add_argument("--interval", type=float, default=2.0)
    return parser


def main() -> int:
    args = build_parser().parse_args()

    client = mqtt.Client()

    # Authentication
    if args.username:
        client.username_pw_set(args.username, args.password)

    # TLS/SSL if enabled
    if args.tls:
        print("⚡ Using TLS/SSL encryption")
        client.tls_set(
            cert_reqs=ssl.CERT_NONE,
            tls_version=ssl.PROTOCOL_TLSv1_2
        )
        client.tls_insecure_set(True)  # Allow self-signed certs

    print(f"Connecting to MQTT broker {args.host}:{args.port} ...")
    client.connect(args.host, args.port, keepalive=60)

    def build_payload():
        speed = args.speed if args.speed is not None else random.randint(0, 120)
        return {
            "device_id": args.device,
            "speed": speed
        }

    def publish_once():
        payload = build_payload()
        client.publish(args.topic, json.dumps(payload), qos=1)
        print(f"Published → {args.topic} : {payload}")

    # Send one message
    publish_once()

    if not args.loop:
        client.disconnect()
        return 0

    # Loop mode
    print(f"Looping every {args.interval}s (Ctrl+C to stop)")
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
