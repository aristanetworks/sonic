#!/usr/bin/env python3

from __future__ import print_function

import argparse
import sys

class Xcvr():
   def __init__(self, xcvrType, xcvrId, bus, addr):
      self.type = xcvrType.upper()
      self.id = xcvrId
      self.bus = bus
      self.addr = addr

   def __eq__(self, other):
      if not isinstance(other, self.__class__):
         return False
      return self.type == other.type and \
             self.id == other.id and \
             self.bus == other.bus and \
             self.addr == other.addr

class XcvrMap():
   def __init__(self, name):
      self.name = '%s_xcvrs' % name
      self.xcvrs = []

   def add(self, xcvr):
      self.xcvrs.append(xcvr)

   def toC(self):
      data = ""
      data += "static const struct xcvr_info %s[] = {\n" % self.name
      for xcvr in self.xcvrs:
         data += '   %s(.id = %s, .bus = "%s", .addr = %#x),\n' % (
               xcvr.type, xcvr.id, xcvr.bus, xcvr.addr)
      data += "};\n"
      return data

   def __eq__(self, other):
      if not isinstance(other, self.__class__):
         return False
      if len(self.xcvrs) != len(other.xcvrs):
         return False
      for s, o in zip(self.xcvrs, other.xcvrs):
         if s != o:
            return False
      return True

class Platform():
   def __init__(self, sid, base, xcvrMap):
      self.sid = sid
      self.base = base
      self.xcvrMap = xcvrMap

   def toC(self):
      return '   PLATFORM("%s", %s),\n' % (self.sid, self.xcvrMap.name)

class SfpEepromGenerator():
   def __init__(self):
      self.xcvrMaps = {}
      self.platforms = []

   def addUniqueXcvrMap(self, xcvrMap):
      for m in self.xcvrMaps.values():
         if m == xcvrMap:
            xcvrMap = m
            break
      self.xcvrMaps[xcvrMap.name] = xcvrMap
      return xcvrMap

   def computePlatform(self, cls):
      platform = cls()
      xcvrMap = XcvrMap(platform.__class__.__name__.lower())
      base = None

      for xcvr in platform.getInventory().getXcvrs().values():
         addr = xcvr.getI2cAddr()
         if addr:
            xcvrMap.add(Xcvr(xcvr.getType(), xcvr.getId(),
                             addr.busName, addr.address))

      xcvrMap = self.addUniqueXcvrMap(xcvrMap)

      for sid in platform.SID:
         self.platforms.append(Platform(sid, base, xcvrMap))

      return True

   def compute(self):
      sys.path.insert(0, '..')
      import arista.core.fixed
      from arista.core import utils
      from arista.core.platform_loader import platform_loader

      from arista.libs import i2c

      # The tables only depend on the static platform definitions. Platform
      # constructors may still look at the host (CPU DPM rail variants), so
      # force simulation and hide the host's I2C buses. The output must not
      # depend on the machine running the build, on /etc/sonic existing, or on
      # which i2c devices it has (an ACPI client such as i2c-PIXA3854:00 made
      # int() fail in getKernelI2cBuses).
      utils.simulation = True
      utils.SMBus = type('SMBus', (utils.NoopObj,), {})
      i2c.getKernelI2cBuses = lambda force=False: {}

      for cls in platform_loader.all_platforms():
         if not issubclass(cls, arista.core.fixed.FixedSystem):
            continue
         self.computePlatform(cls)

   def toC(self):
      data = ""
      for xcvrMap in self.xcvrMaps.values():
         data += xcvrMap.toC()
         data += "\n"
      data += "static const struct platform_info platforms[] = {\n"
      for platform in self.platforms:
         data += platform.toC()
      data += "};\n"
      return data

def parseArgs(args):
   parser = argparse.ArgumentParser()
   parser.add_argument('output', help='Output file for the generation')
   return parser.parse_args(args)

def main(args):
   args = parseArgs(args)

   gen = SfpEepromGenerator()
   gen.compute()
   code = gen.toC()

   path = "/dev/stdout" if args.output == "-" else args.output
   with open(path, 'w') as f:
      f.write(code)

if __name__ == '__main__':
   main(sys.argv[1:])
