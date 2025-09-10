import json
import logging
from datetime import datetime
import paho.mqtt.client as mqtt
from django.utils.timezone import make_aware

from .models import SolarSystem, SolarTelemetry

logger = logging.getLogger(__name__)

MQTT_BROKER_HOST = "localhost"
MQTT_BROKER_PORT = 1883
MQTT_TOPIC = "telemetry/+/data"

class MqttConsumer:
    def __init__(self):
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message

    def on_connect(self, client, userdata, flags, rc, properties):
        if rc == 0:
            logger.info("Connected to MQTT Broker!")
            client.subscribe(MQTT_TOPIC)
        else:
            logger.error(f"Failed to connect, return code {rc}\n")

    def on_message(self, client, userdata, msg):
        logger.info(f"Received message from topic {msg.topic}")
        try:
            # Extract system_id from topic, e.g., "telemetry/some_uuid/data" -> "some_uuid"
            topic_parts = msg.topic.split('/')
            if len(topic_parts) != 3 or topic_parts[0] != 'telemetry' or topic_parts[2] != 'data':
                logger.warning(f"Invalid topic format: {msg.topic}")
                return

            system_id = topic_parts[1]
            payload = json.loads(msg.payload.decode())

            # Find the solar system
            try:
                solar_system = SolarSystem.objects.get(system_id=system_id)
            except SolarSystem.DoesNotExist:
                logger.error(f"No solar system found for system_id: {system_id}")
                return

            # Create and save telemetry data
            telemetry = SolarTelemetry.objects.create(
                system=solar_system,
                timestamp=datetime.fromisoformat(payload['timestamp']),
                production_watts=payload['production_watts'],
                consumption_watts=payload['consumption_watts'],
                grid_import_watts=payload['grid_import_watts'],
                grid_export_watts=payload['grid_export_watts'],
                battery_soc_percent=payload['battery_soc_percent'],
                battery_flow_watts=payload['battery_flow_watts'],
            )
            logger.info(f"Saved telemetry data for system {system_id} at {telemetry.timestamp}")

        except json.JSONDecodeError:
            logger.error("Failed to decode JSON payload")
        except KeyError as e:
            logger.error(f"Missing key in payload: {e}")
        except Exception as e:
            logger.error(f"An unexpected error occurred: {e}", exc_info=True)

    def run(self):
        self.client.connect(MQTT_BROKER_HOST, MQTT_BROKER_PORT, 60)
        # Blocking call that processes network traffic, dispatches callbacks and
        # handles reconnecting.
        self.client.loop_forever()
