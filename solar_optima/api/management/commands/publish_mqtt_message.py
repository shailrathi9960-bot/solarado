import json
import uuid
from datetime import datetime
from django.core.management.base import BaseCommand
import paho.mqtt.client as mqtt

# In a real app, you'd get this from the database, but we'll hardcode one for testing.
TEST_SYSTEM_ID = "a1b2c3d4-e5f6-7890-1234-567890abcdef"
MQTT_BROKER_HOST = "localhost"
MQTT_BROKER_PORT = 1883
MQTT_TOPIC = f"telemetry/{TEST_SYSTEM_ID}/data"

class Command(BaseCommand):
    help = 'Publishes a sample MQTT message for testing the consumer.'

    def handle(self, *args, **options):
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

        try:
            client.connect(MQTT_BROKER_HOST, MQTT_BROKER_PORT, 60)
            self.stdout.write(f"Connected to MQTT broker at {MQTT_BROKER_HOST}.")
        except Exception as e:
            self.stderr.write(self.style.ERROR(f"Failed to connect to MQTT broker: {e}"))
            return

        payload = {
            "timestamp": datetime.utcnow().isoformat(),
            "production_watts": 1500,
            "consumption_watts": 500,
            "grid_import_watts": 0,
            "grid_export_watts": 1000,
            "battery_soc_percent": 85.5,
            "battery_flow_watts": -200, # Negative for charging
        }

        payload_str = json.dumps(payload)

        result = client.publish(MQTT_TOPIC, payload_str)

        if result.rc == mqtt.MQTT_ERR_SUCCESS:
            self.stdout.write(self.style.SUCCESS(f"Successfully published message to topic '{MQTT_TOPIC}'"))
        else:
            self.stderr.write(self.style.ERROR(f"Failed to publish message. Return code: {result.rc}"))

        client.disconnect()
        self.stdout.write("Disconnected from broker.")
