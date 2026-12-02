class LEDAlert:

    def __init__(self, pin):
        from gpiozero import LED

        self.led = LED(pin, initial_value=False)

    def on(self):
        self.led.on()

    def off(self):
        self.led.off()

    def update(self, alert):
        if alert:
            self.on()
        else:
            self.off()

    def release(self):
        self.led.off()
        self.led.close()
