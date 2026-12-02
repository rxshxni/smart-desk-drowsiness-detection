from config import (
    MIN_TEMP_F,
    MAX_TEMP_F,
    MIN_HUMIDITY,
    MAX_HUMIDITY,
    LOW_LIGHT_THRESHOLD,
    HIGH_LIGHT_THRESHOLD
)


class EnvironmentMonitor:

    def evaluate(self, temperature_c, humidity, light):

        temperature_f = None

        if temperature_c is not None:
            temperature_f = temperature_c * 9 / 5 + 32

        # Temperature evaluation
        if temperature_f is None:
            temp_status = "SENSOR UNAVAILABLE"
            temp_advice = "Check temperature sensor."
            temp_color = (150, 150, 150)

        elif temperature_f < MIN_TEMP_F:
            temp_status = "ROOM TOO COLD"
            temp_advice = "Raise room temperature."
            temp_color = (255, 180, 70)

        elif temperature_f > MAX_TEMP_F:
            temp_status = "ROOM TOO WARM"
            temp_advice = "Lower room temperature."
            temp_color = (0, 165, 255)

        else:
            temp_status = "COMFORTABLE TEMPERATURE"
            temp_advice = "Maintain current temperature."
            temp_color = (80, 220, 80)

        # Humidity evaluation
        if humidity is None:
            humidity_status = "Sensor unavailable"

        elif humidity < MIN_HUMIDITY:
            humidity_status = "Too dry"

        elif humidity > MAX_HUMIDITY:
            humidity_status = "Consider reducing humidity"

        else:
            humidity_status = "Comfortable"

        # Light evaluation
        if light is None:
            light_status = "Sensor unavailable"

        elif light < LOW_LIGHT_THRESHOLD:
            light_status = "Too dark - increase lighting"

        elif light > HIGH_LIGHT_THRESHOLD:
            light_status = "High sensor level - check glare"

        else:
            light_status = "Normal sensor level"

        return {
            "temperature_c": temperature_c,
            "temperature_f": temperature_f,
            "humidity": humidity,
            "light": light,
            "temp_status": temp_status,
            "temp_advice": temp_advice,
            "temp_color": temp_color,
            "humidity_status": humidity_status,
            "light_status": light_status
        }
