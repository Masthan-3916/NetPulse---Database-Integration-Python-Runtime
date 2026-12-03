class DeviceError(Exception):
    pass


class DuplicateDeviceError(DeviceError):
    pass


class DeviceNotFoundError(DeviceError):
    pass