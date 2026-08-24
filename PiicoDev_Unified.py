# PiicoDev Unified I2C driver (MicroPython-only, simplified for Raspberry Pi Pico)

from machine import I2C, Pin
from utime import sleep_ms

i2c_err_str = 'PiicoDev could not communicate with module at address 0x{:02X}, check wiring'

class I2CBase:
    def writeto_mem(self, addr, memaddr, buf, *, addrsize=8):
        raise NotImplementedError()

    def readfrom_mem(self, addr, memaddr, nbytes, *, addrsize=8):
        raise NotImplementedError()

    def write8(self, addr, reg, data):
        raise NotImplementedError()

    def read16(self, addr, reg):
        raise NotImplementedError()

class I2CUnifiedMachine(I2CBase):
    def __init__(self, bus=0, freq=400000, sda=Pin(0), scl=Pin(1)):
        """
        MicroPython-only unified I2C driver.
        Default pins:
            SDA = GP0
            SCL = GP1
        These work reliably on Raspberry Pi Pico (2020).
        """
        self.i2c = I2C(bus, scl=scl, sda=sda, freq=freq)

        # Bind native methods
        self.writeto_mem = getattr(self.i2c, "writeto_mem")
        self.readfrom_mem = getattr(self.i2c, "readfrom_mem")

    def write8(self, addr, reg, data):
        if reg is None:
            self.i2c.writeto(addr, data)
        else:
            self.i2c.writeto(addr, reg + data)

    def read16(self, addr, reg):
        self.i2c.writeto(addr, reg, False)
        return self.i2c.readfrom(addr, 2)

    def scan(self):
        return self.i2c.scan()

def create_unified_i2c(bus=0, freq=400000, sda=Pin(0), scl=Pin(1)):
    """
    Create a unified I2C object for Raspberry Pi Pico.
    Always uses:
        SDA = GP0
        SCL = GP1
    """
    return I2CUnifiedMachine(bus=bus, freq=freq, sda=sda, scl=scl)
