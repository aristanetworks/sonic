from unittest import mock

# Several tests build every platform while pytest collects them. Platform
# constructors resolve i2c bus names against the sysfs of the machine running
# the tests (for example the CPU DPM rail variant lookup in CrowCpu), so the
# result depended on the host and failed on any machine with an ACPI i2c client
# such as i2c-PIXA3854:00. Present an empty set of buses to every test.
_hostBuses = mock.patch('arista.libs.i2c.getKernelI2cBuses',
                        lambda force=False: {})

def pytest_configure(config):
   _hostBuses.start()

def pytest_unconfigure(config):
   _hostBuses.stop()
