DOMAIN = "eastron_sdm72d"

CONF_CONNECTION_TYPE = "connection_type"
CONF_SLAVE_ID = "slave_id"
CONF_SERIAL_PORT = "serial_port"
CONF_BAUDRATE = "baudrate"
CONF_PARITY = "parity"
CONF_STOPBITS = "stopbits"
CONF_SCAN_INTERVAL = "scan_interval"
CONF_METER_PASSWORD = "meter_password"

CONNECTION_TCP = "tcp"
CONNECTION_RTU = "rtu"
CONNECTION_TCP_RTU = (
    "tcp_rtu"  # RTU framing over TCP — transparent serial-to-Ethernet gateway
)

DEFAULT_PORT = 502
DEFAULT_SLAVE_ID = 1
DEFAULT_BAUDRATE = 9600
DEFAULT_PARITY = "N"
DEFAULT_STOPBITS = 1
DEFAULT_SCAN_INTERVAL = 30
DEFAULT_METER_PASSWORD = 1000  # factory default of the meter
