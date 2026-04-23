import json
import logging

logger = logging.getLogger(__name__)

climate_config_topic = "homeassistant/climate/tydom/{id}/config"
climate_json_attributes_topic = "climate/tydom/{id}/state"
temperature_command_topic = "climate/tydom/{id}/set_takao_setpoint"
temperature_state_topic = "climate/tydom/{id}/setpoint"
current_temperature_topic = "climate/tydom/{id}/temperature"
mode_state_topic = "climate/tydom/{id}/hvacMode"
mode_command_topic = "climate/tydom/{id}/set_takao_hvacMode"
fan_mode_state_topic = "climate/tydom/{id}/fan_mode"
fan_mode_command_topic = "climate/tydom/{id}/set_takao_fanMode"
swing_mode_state_topic = "climate/tydom/{id}/swing_mode"
swing_mode_command_topic = "climate/tydom/{id}/set_takao_louverPosition"
action_topic = "climate/tydom/{id}/action"


class Takao:
    def __init__(self, tydom_attributes, mqtt=None):
        self.config_topic = None
        self.config = None
        self.device = None
        self.attributes = tydom_attributes
        self.device_id = self.attributes["device_id"]
        self.endpoint_id = self.attributes["endpoint_id"]
        self.id = self.attributes["id"]
        self.name = self.attributes["name"]
        self.mqtt = mqtt

    async def setup(self):
        self.device = {
            "manufacturer": "Atlantic Group",
            "model": "Takao Split",
            "name": self.name,
            "identifiers": self.id,
        }
        self.config_topic = climate_config_topic.format(id=self.id)
        self.config = {
            "name": None,
            "unique_id": self.id,
            "device": self.device,
            "temperature_command_topic": temperature_command_topic.format(id=self.id),
            "temperature_state_topic": temperature_state_topic.format(id=self.id),
            "current_temperature_topic": current_temperature_topic.format(id=self.id),
            "mode_state_topic": mode_state_topic.format(id=self.id),
            "mode_command_topic": mode_command_topic.format(id=self.id),
            "fan_mode_state_topic": fan_mode_state_topic.format(id=self.id),
            "fan_mode_command_topic": fan_mode_command_topic.format(id=self.id),
            "fan_modes": ["AUTO", "LOW", "MEDIUM", "HIGH"],
            "swing_mode_state_topic": swing_mode_state_topic.format(id=self.id),
            "swing_mode_command_topic": swing_mode_command_topic.format(id=self.id),
            "swing_modes": [
                "CLOSED",
                "QUARTER_OPEN",
                "HALF_OPEN",
                "THREE_QUARTERS_OPEN",
                "OPEN",
            ],
            "json_attributes_topic": climate_json_attributes_topic.format(id=self.id),
            "action_topic": action_topic.format(id=self.id),
            "modes": ["off", "heat", "cool", "auto"],
            "min_temp": 16,
            "max_temp": 30,
            "temperature_unit": "C",
        }

        if self.mqtt is not None and self.mqtt.mqtt_client is not None:
            self.mqtt.mqtt_client.publish(
                self.config_topic, json.dumps(self.config), qos=0, retain=True
            )

    async def update(self):
        await self.setup()
        if self.mqtt is None or self.mqtt.mqtt_client is None:
            return

        current_temp = self.attributes.get("ambientTemperature")
        setpoint = self.attributes.get("setpoint")
        authorization = self.attributes.get("authorization")
        fan_mode = self.attributes.get("speedString")
        swing_mode = self.attributes.get("louverPosition")

        if current_temp is not None:
            self.mqtt.mqtt_client.publish(
                self.config["current_temperature_topic"],
                current_temp,
                qos=0,
                retain=True,
            )

        if setpoint is not None:
            self.mqtt.mqtt_client.publish(
                self.config["temperature_state_topic"],
                setpoint,
                qos=0,
                retain=True,
            )

        if authorization == "STOP":
            hvac_mode = "off"
        elif authorization == "COOLING":
            hvac_mode = "cool"
        else:
            hvac_mode = "heat"

        self.mqtt.mqtt_client.publish(
            self.config["mode_state_topic"], hvac_mode, qos=0, retain=True
        )

        if fan_mode is not None:
            self.mqtt.mqtt_client.publish(
                self.config["fan_mode_state_topic"], fan_mode, qos=0, retain=True
            )

        if swing_mode is not None:
            self.mqtt.mqtt_client.publish(
                self.config["swing_mode_state_topic"], swing_mode, qos=0, retain=True
            )

        if current_temp is not None and setpoint is not None:
            if hvac_mode == "off":
                hvac_action = "off"
            elif hvac_mode == "cool":
                hvac_action = "idle" if current_temp < setpoint else "cooling"
            else:
                hvac_action = "idle" if current_temp > setpoint else "heating"
            self.mqtt.mqtt_client.publish(
                self.config["action_topic"], hvac_action, qos=0, retain=True
            )

        self.mqtt.mqtt_client.publish(
            self.config["json_attributes_topic"], self.attributes, qos=0, retain=True
        )
        logger.info("Takao climate created / updated : %s %s", self.name, self.id)

    @staticmethod
    async def put_temperature(tydom_client, device_id, endpoint_id, setpoint):
        logger.info("Takao setpoint update (device=%s, value=%s)", device_id, setpoint)
        if setpoint != "":
            await tydom_client.put_devices_data(device_id, endpoint_id, "setpoint", setpoint)

    @staticmethod
    async def put_hvac_mode(tydom_client, device_id, endpoint_id, hvac_mode):
        logger.info("Takao hvac mode update (device=%s, mode=%s)", device_id, hvac_mode)
        if hvac_mode == "off":
            await tydom_client.put_devices_data(device_id, endpoint_id, "thermicLevel", "STOP")
            await tydom_client.put_devices_data(device_id, endpoint_id, "authorization", "STOP")
            await tydom_client.put_devices_data(device_id, endpoint_id, "hvacMode", "off")
        elif hvac_mode == "cool":
            await tydom_client.put_devices_data(device_id, endpoint_id, "thermicLevel", "")
            await tydom_client.put_devices_data(
                device_id, endpoint_id, "authorization", "COOLING"
            )
            await tydom_client.put_devices_data(device_id, endpoint_id, "hvacMode", "cool")
        elif hvac_mode == "auto":
            await tydom_client.put_devices_data(
                device_id, endpoint_id, "localMode", "NORMAL"
            )
            await tydom_client.put_devices_data(device_id, endpoint_id, "hvacMode", "auto")
        else:
            await tydom_client.put_devices_data(device_id, endpoint_id, "thermicLevel", "")
            await tydom_client.put_devices_data(
                device_id, endpoint_id, "authorization", "HEATING"
            )
            await tydom_client.put_devices_data(device_id, endpoint_id, "hvacMode", "heat")

    @staticmethod
    async def put_fan_mode(tydom_client, device_id, endpoint_id, fan_mode):
        logger.info("Takao fan mode update (device=%s, mode=%s)", device_id, fan_mode)
        if fan_mode != "":
            await tydom_client.put_devices_data(device_id, endpoint_id, "speedString", fan_mode)

    @staticmethod
    async def put_louver_position(tydom_client, device_id, endpoint_id, louver_position):
        logger.info(
            "Takao louver position update (device=%s, value=%s)",
            device_id,
            louver_position,
        )
        if louver_position != "":
            await tydom_client.put_devices_data(
                device_id, endpoint_id, "louverPosition", louver_position
            )
