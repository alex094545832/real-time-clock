# MicroPython RV3028 Driver (Simplified for Raspberry Pi Pico)
# Works with your simplified PiicoDev_Unified.py (GP0 SDA, GP1 SCL)

from PiicoDev_Unified import create_unified_i2c

_dayNames=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']

_I2C_ADDRESS = 0x52
_SEC = 0x00
_MIN = 0x01
_HOUR = 0x02
_DAY = 0x04
_MONTH = 0x05
_YEAR = 0x06
_ALMIN = 0x07
_STATUS = 0x0E
_CTRL1 = 0x0F
_CTRL2 = 0x10
_CIM = 0x12
_ECTRL = 0x13
_SECTS = 0x15
_DAYTS = 0x18
_UNIX = 0x1B
_REG_ID = 0x28
_EE_CLKOUT = 0x35
_EE_BACKUP = 0x37

def _setBit(x, n): return x | (1 << n)
def _clearBit(x, n): return x & ~(1 << n)
def _writeBit(x, n, b): return _setBit(x,n) if b else _clearBit(x,n)
def _readBit(x, n): return (x >> n) & 1
def _writeCrumb(x, n, c):
    x = _writeBit(x, n,   (c & 1))
    x = _writeBit(x, n+1, (c >> 1) & 1)
    return x
def _writeTribit(x,n,c):
    x = _writeBit(x, n,   (c & 1))
    x = _writeBit(x, n+1, (c >> 1) & 1)
    x = _writeBit(x, n+2, (c >> 2) & 1)
    return x

def _bcdDecode(val): return (val>>4)*10 + (val&0x0F)
def _bcdEncode(val): return ((val//10)<<4) | (val%10)

class PiicoDev_RV3028:
    def __init__(self, bus=0, freq=400000, addr=_I2C_ADDRESS):
        # Use your simplified unified driver (GP0 SDA, GP1 SCL)
        self.i2c = create_unified_i2c(bus=bus, freq=freq)

        self.addr = addr

        # Check device ID
        try:
            part = self.i2c.readfrom_mem(self.addr, _REG_ID, 1)[0]
        except Exception as e:
            print("RV3028 not responding at 0x52 — check wiring")
            raise e

        self._weekday = 0
        self.alarmHours = 0
        self.alarmMinutes = 0
        self.alarmWeekdayDate = 0
        self.alarm_ampm = 'AM'

        self.setBatterySwitchover()
        self.configTrickleCharger()
        self.setTrickleCharger()
        self.getDateTime()

    def _read(self, reg, N):
        try:
            return int.from_bytes(self.i2c.readfrom_mem(self.addr, reg, N), 'little')
        except:
            print("Error reading RV3028")
            return None

    def _write(self, reg, data):
        try:
            self.i2c.writeto_mem(self.addr, reg, data)
        except:
            print("Error writing RV3028")

    def getUnixTime(self):
        return self._read(_UNIX, 4)

    def setUnixTime(self, t):
        self._write(_UNIX, t.to_bytes(4, 'little'))

    def setBatterySwitchover(self, state=True):
        tmp = self._read(_EE_BACKUP, 1)
        tmp = _writeCrumb(tmp, 2, 0b01 if state else 0b00)
        self._write(_EE_BACKUP, tmp.to_bytes(1,'little'))

    def setTrickleCharger(self, state=True):
        tmp = self._read(_EE_BACKUP, 1)
        tmp = _writeBit(tmp, 5, 1 if state else 0)
        self._write(_EE_BACKUP, tmp.to_bytes(1,'little'))

    def configTrickleCharger(self, R='3k'):
        tmp = self._read(_EE_BACKUP, 1)
        tmp = _setBit(tmp, 7)
        table = {'3k':0b00,'5k':0b01,'9k':0b10,'15k':0b11}
        tmp = _writeCrumb(tmp, 0, table.get(R,0b00))
        self._write(_EE_BACKUP, tmp.to_bytes(1,'little'))

    def getDateTime(self, eventTimestamp=False):
        if not eventTimestamp:
            raw = self.i2c.readfrom_mem(self.addr, _SEC, 7)
        else:
            raw = self.i2c.readfrom_mem(self.addr, _SECTS, 6)

        self.second = _bcdDecode(raw[0])
        self.minute = _bcdDecode(raw[1])
        self.hour   = _bcdDecode(raw[2])
        self._weekday = raw[3]
        self.day    = _bcdDecode(raw[4])
        self.month  = _bcdDecode(raw[5])
        self.year   = _bcdDecode(raw[6])

    def setDateTime(self):
        yr = self.year if self.year < 100 else self.year - 2000
        hrs = _bcdEncode(self.hour)
        self._write(_SEC, bytes([
            _bcdEncode(self.second),
            _bcdEncode(self.minute),
            hrs,
            self._weekday,
            _bcdEncode(self.day),
            _bcdEncode(self.month),
            _bcdEncode(yr)
        ]))

    def timestamp(self):
        return f"{self.year+2000:04d}-{self.month:02d}-{self.day:02d} {self.hour:02d}:{self.minute:02d}:{self.second:02d}"
