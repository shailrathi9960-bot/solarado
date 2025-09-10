from django.core.management.base import BaseCommand
from api.consumers import MqttConsumer
import logging

class Command(BaseCommand):
    help = 'Starts the MQTT consumer to listen for telemetry data.'

    def handle(self, *args, **options):
        logging.basicConfig(level=logging.INFO)
        self.stdout.write("Starting MQTT consumer...")
        consumer = MqttConsumer()
        try:
            consumer.run()
        except KeyboardInterrupt:
            self.stdout.write("Stopping MQTT consumer...")
