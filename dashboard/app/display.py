import logging

from app.config import DISPLAY_HEIGHT, DISPLAY_WIDTH


logger = logging.getLogger(__name__)


class DisplayDriver:
    def __init__(self):
        self.enabled = False
        self.error = None
        self._display = None

        try:
            import board
            import digitalio
            from adafruit_rgb_display import st7735

            cs_pin = digitalio.DigitalInOut(board.CE0)
            dc_pin = digitalio.DigitalInOut(board.D25)
            reset_pin = digitalio.DigitalInOut(board.D24)

            self._display = st7735.ST7735R(
                board.SPI(),
                cs=cs_pin,
                dc=dc_pin,
                rst=reset_pin,
                width=DISPLAY_WIDTH,
                height=DISPLAY_HEIGHT,
                rotation=270,
                x_offset=2,
                y_offset=3,
                baudrate=24000000,
            )
            self.enabled = True
            logger.info("Display enabled: %sx%s", DISPLAY_WIDTH, DISPLAY_HEIGHT)
        except Exception as exc:
            self.error = str(exc)
            logger.warning("Display disabled: %s", self.error)

    def show(self, image):
        if not self.enabled:
            return

        self._display.image(image)
