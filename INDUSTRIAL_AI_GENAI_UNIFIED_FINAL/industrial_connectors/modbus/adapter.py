class ModbusReadOnlyAdapter:
    """Integration contract only; no writes are implemented."""
    def connect(self):
        raise NotImplementedError("Live Modbus integration is not enabled in this release.")

    def read_registers(self, addresses):
        raise NotImplementedError("Configure approved read-only register mapping.")
