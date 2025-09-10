import json
import uuid
from datetime import datetime
from unittest.mock import patch, MagicMock

from django.test import TestCase
from django.utils.timezone import make_aware

from .consumers import MqttConsumer
from .models import User, SolarSystem

class MqttConsumerTests(TestCase):

    def setUp(self):
        """Set up a user and solar system for testing."""
        self.user = User.objects.create_user(email='test@example.com', password='password')
        self.system = SolarSystem.objects.create(
            user=self.user,
            system_id=uuid.uuid4(),
            inverter_brand='ENPHASE',
            battery_capacity_kwh=10.0,
            panel_peak_power_kw=5.0,
        )
        self.consumer = MqttConsumer()

    @patch('api.consumers.SolarTelemetry.objects.create')
    @patch('api.consumers.SolarSystem.objects.get')
    def test_on_message_success(self, mock_get_system, mock_create_telemetry):
        """Test that a valid message is processed and saved correctly."""
        mock_get_system.return_value = self.system

        topic = f"telemetry/{self.system.system_id}/data"
        payload = {
            "timestamp": "2023-01-01T12:00:00Z",
            "production_watts": 1500,
            "consumption_watts": 500,
            "grid_import_watts": 0,
            "grid_export_watts": 1000,
            "battery_soc_percent": 85.5,
            "battery_flow_watts": -200,
        }

        # Mock the message object that paho-mqtt provides
        msg = MagicMock()
        msg.topic = topic
        msg.payload = json.dumps(payload).encode('utf-8')

        self.consumer.on_message(None, None, msg)

        mock_get_system.assert_called_once_with(system_id=str(self.system.system_id))
        mock_create_telemetry.assert_called_once()
        # You could add more detailed assertions on the arguments to create() if needed

    @patch('api.consumers.logger')
    def test_on_message_invalid_json(self, mock_logger):
        """Test that an invalid JSON payload is handled gracefully."""
        topic = f"telemetry/{self.system.system_id}/data"

        msg = MagicMock()
        msg.topic = topic
        msg.payload = b'this is not json'

        self.consumer.on_message(None, None, msg)
        mock_logger.error.assert_called_with("Failed to decode JSON payload")

    @patch('api.consumers.logger')
    @patch('api.consumers.SolarSystem.objects.get')
    def test_on_message_system_not_found(self, mock_get_system, mock_logger):
        """Test that a message for a non-existent system is handled."""
        mock_get_system.side_effect = SolarSystem.DoesNotExist

        non_existent_uuid = uuid.uuid4()
        topic = f"telemetry/{non_existent_uuid}/data"
        payload = {"timestamp": "2023-01-01T12:00:00Z"} # minimal payload

        msg = MagicMock()
        msg.topic = topic
        msg.payload = json.dumps(payload).encode('utf-8')

        self.consumer.on_message(None, None, msg)
        mock_logger.error.assert_called_with(f"No solar system found for system_id: {non_existent_uuid}")

    @patch('api.consumers.logger')
    def test_on_message_invalid_topic(self, mock_logger):
        """Test that a message with a malformed topic is ignored."""
        msg = MagicMock()
        msg.topic = "this/is/an/invalid/topic"
        msg.payload = b'{}'

        self.consumer.on_message(None, None, msg)
        mock_logger.warning.assert_called_with(f"Invalid topic format: {msg.topic}")
