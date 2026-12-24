import sys
import time

HAS_SMBUS = False
if sys.platform != "win32":
    try:
        import smbus
        HAS_SMBUS = True
    except:
        HAS_SMBUS = False

class LCD:
    def __init__(self, addr=0x27):
        self.ADDR = addr
        self.WIDTH = 16
        self.LINE_1 = 0x80
        self.LINE_2 = 0xC0
        self.CHR = 1
        self.CMD = 0
        self.BACKLIGHT = 0x08
        self.ENABLE = 0b00000100

        if HAS_SMBUS:
            self.bus = smbus.SMBus(1)
            for byte in [0x33, 0x32, 0x06, 0x0C, 0x28, 0x01]:
                self.lcd_byte(byte, self.CMD)

    def lcd_byte(self, bits, mode):
        if not HAS_SMBUS: return
        high = mode | (bits & 0xF0) | self.BACKLIGHT
        low = mode | ((bits << 4) & 0xF0) | self.BACKLIGHT
        self.bus.write_byte(self.ADDR, high)
        self.toggle(high)
        self.bus.write_byte(self.ADDR, low)
        self.toggle(low)

    def toggle(self, bits):
        time.sleep(0.0005)
        self.bus.write_byte(self.ADDR, (bits | self.ENABLE))
        time.sleep(0.0005)
        self.bus.write_byte(self.ADDR, (bits & ~self.ENABLE))
        time.sleep(0.0005)

    def display(self, text, line=1):
        if not HAS_SMBUS:
            print(f"LCD SIM [L{line}]: {text}")
            return
        addr = self.LINE_1 if line == 1 else self.LINE_2
        self.lcd_byte(addr, self.CMD)
        text = text.ljust(self.WIDTH, " ")
        for char in text[:self.WIDTH]:
            self.lcd_byte(ord(char), self.CHR)

    def clear(self):
        if HAS_SMBUS: self.lcd_byte(0x01, self.CMD)

# Global Instance
_lcd_instance = LCD()

def update_lcd(line1, line2=""):
    _lcd_instance.display(line1, 1)
    _lcd_instance.display(line2, 2)

def clear_lcd():
    _lcd_instance.clear()