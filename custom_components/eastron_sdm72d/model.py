"""Register model for the Eastron SDM72D-M-2.

Every published measurement is a 32-bit IEEE 754 float held in two consecutive
input registers (function code 04), addressed as documented in the SDM72D-M-2
Modbus protocol sheet. Addresses below are the protocol addresses, i.e. what
goes on the wire, not the 3xxxx display convention.
"""

from __future__ import annotations

from modbus_connection.model import Component, float32


class SDM72D(Component):
    """The measurement block of an SDM72D-M-2."""

    # All measurements live in the input-register space (FC04).
    register_space = "input"

    # The meter answers a maximum of 30 parameters (60 registers) per request.
    max_span = 60

    # The address map is sparse. Declaring the readable ranges keeps the planner
    # from bridging a gap into addresses outside the map. Inside a range it does
    # bridge the unmapped registers: the meter answers those with 0.0 rather than
    # an exception (checked on a live SDM72D-M-2), and the values are ignored.
    register_ranges = (
        (0x0000, 0x0023),  # per-phase voltage, current, power, VA, var, PF
        (0x002A, 0x0031),  # average line-to-neutral voltage, line currents
        (0x0034, 0x004B),  # totals, power factor, frequency, import/export
        (0x00C8, 0x00CF),  # line-to-line voltages
        (0x00E0, 0x00E1),  # neutral current
        (0x0156, 0x0159),  # total active energy (import + export), reactive
        (0x0180, 0x018D),  # resettable total / import / export / net
        (0x0500, 0x0503),  # total import / export active power
    )

    # -- Voltage, line-to-neutral -----------------------------------------
    voltage_l1 = float32(0x0000, unit="V")
    voltage_l2 = float32(0x0002, unit="V")
    voltage_l3 = float32(0x0004, unit="V")
    avg_voltage = float32(0x002A, unit="V")

    # -- Voltage, line-to-line --------------------------------------------
    voltage_l1_l2 = float32(0x00C8, unit="V")
    voltage_l2_l3 = float32(0x00CA, unit="V")
    voltage_l3_l1 = float32(0x00CC, unit="V")
    avg_line_voltage = float32(0x00CE, unit="V")

    # -- Current ----------------------------------------------------------
    current_l1 = float32(0x0006, unit="A")
    current_l2 = float32(0x0008, unit="A")
    current_l3 = float32(0x000A, unit="A")
    avg_current = float32(0x002E, unit="A")
    sum_current = float32(0x0030, unit="A")
    # NOT 0x0030: that address holds the sum of line currents, which differs
    # from the neutral current on an unbalanced three-phase load.
    neutral_current = float32(0x00E0, unit="A")

    # -- Active power -----------------------------------------------------
    power_l1 = float32(0x000C, unit="W")
    power_l2 = float32(0x000E, unit="W")
    power_l3 = float32(0x0010, unit="W")
    total_power = float32(0x0034, unit="W")
    # Instantaneous import / export active power, both reported as positive
    # numbers: whichever direction is idle reads zero.
    import_power = float32(0x0500, unit="W")
    export_power = float32(0x0502, unit="W")

    # -- Apparent power ---------------------------------------------------
    apparent_power_l1 = float32(0x0012, unit="VA")
    apparent_power_l2 = float32(0x0014, unit="VA")
    apparent_power_l3 = float32(0x0016, unit="VA")
    total_va = float32(0x0038, unit="VA")

    # -- Reactive power ---------------------------------------------------
    reactive_power_l1 = float32(0x0018, unit="var")
    reactive_power_l2 = float32(0x001A, unit="var")
    reactive_power_l3 = float32(0x001C, unit="var")
    total_var = float32(0x003C, unit="var")

    # -- Power factor -----------------------------------------------------
    power_factor_l1 = float32(0x001E)
    power_factor_l2 = float32(0x0020)
    power_factor_l3 = float32(0x0022)
    power_factor = float32(0x003E)

    # -- Frequency --------------------------------------------------------
    frequency = float32(0x0046, unit="Hz")

    # -- Energy counters --------------------------------------------------
    import_energy = float32(0x0048, unit="kWh")
    export_energy = float32(0x004A, unit="kWh")
    total_energy = float32(0x0156, unit="kWh")
    net_energy = float32(0x018C, unit="kWh")
    total_reactive_energy = float32(0x0158, unit="kvarh")

    # -- Resettable energy counters ---------------------------------------
    # Cleared by SDM72DMeter.async_reset_energy(); the counters above are not.
    resettable_import = float32(0x0184, unit="kWh")
    resettable_export = float32(0x0186, unit="kWh")
    resettable_total = float32(0x0180, unit="kWh")
