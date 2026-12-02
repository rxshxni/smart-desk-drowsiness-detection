class TouchSensor:

    def __init__(self, pin):
        from gpiozero import Button

        self.sensor = Button(
            pin,
            pull_up=False,
            bounce_time=0.15
        )

        self.active = False
        self.previous_state = self.sensor.is_pressed

    def update(self):
        current_state = self.sensor.is_pressed

        # Toggle only when a new touch occurs.
        if current_state and not self.previous_state:
            self.active = not self.active

        self.previous_state = current_state

        return self.active

    def release(self):
        self.sensor.close()
