
import os
import re
from collections import OrderedDict

# /sys/bus/i2c/devices holds adapters (i2c-<N>) and clients (<N>-<addr>), but
# ACPI enumerated clients on the host are also named i2c-<HID>:<N>, for example
# i2c-PIXA3854:00 for a laptop touchpad. Only i2c-<N> is an adapter.
_I2C_BUS_RE = re.compile(r'^i2c-(\d+)$')

def kernelI2cBusId(name):
   """Returns the bus number for an i2c adapter entry name, else None"""
   match = _I2C_BUS_RE.match(name)
   return int(match.group(1)) if match else None

_i2cBuses = OrderedDict()
def getKernelI2cBuses(force=False):
   if _i2cBuses and not force:
      return _i2cBuses
   _i2cBuses.clear()
   buses = {}
   root = '/sys/bus/i2c/devices'
   sysfsBuses = [x for x in os.listdir(root) if kernelI2cBusId(x) is not None]
   for busName in sorted(sysfsBuses, key=kernelI2cBusId):
      busId = kernelI2cBusId(busName)
      with open(os.path.join(root, busName, 'name')) as f:
         buses[busId] = f.read().rstrip()
   return buses

def i2cBusFromName(name, idx=0, force=False):
   buses = getKernelI2cBuses(force=force)
   for busId, busName in buses.items():
      if name == busName:
         if idx > 0:
            idx -= 1
         else:
            return busId
   return None

