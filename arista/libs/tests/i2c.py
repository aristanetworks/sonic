from ...tests.testing import unittest
from ..i2c import kernelI2cBusId


class I2cTest(unittest.TestCase):
   def testAdapterNames(self):
      self.assertEqual(kernelI2cBusId('i2c-0'), 0)
      self.assertEqual(kernelI2cBusId('i2c-17'), 17)

   def testClientNamesAreNotAdapters(self):
      self.assertIsNone(kernelI2cBusId('17-0050'))

   def testAcpiClientNamesAreNotAdapters(self):
      # Host devices such as a laptop touchpad enumerate as i2c-<HID>:<N>
      self.assertIsNone(kernelI2cBusId('i2c-PIXA3854:00'))
      self.assertIsNone(kernelI2cBusId('i2c-'))
      self.assertIsNone(kernelI2cBusId('i2c-1x'))
