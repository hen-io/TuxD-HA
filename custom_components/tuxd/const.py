DOMAIN = "tuxd"
WS_PATH = "/api/tuxd/ws"

IMAGES_URL_PREFIX = "/api/tuxd/images"
ENTITY_PICTURE_LOGO = f"{IMAGES_URL_PREFIX}/logo.png"

DISTRO_LOGOS = {
    "ubuntu": "ubuntu", "debian": "debian", "fedora": "fedora", "arch": "archlinux",
    "archlinux": "archlinux", "linuxmint": "linuxmint", "opensuse": "opensuse",
    "opensuse-leap": "opensuse", "opensuse-tumbleweed": "opensuse", "sles": "opensuse",
    "rhel": "redhat", "centos": "centos", "alpine": "alpinelinux", "rocky": "rockylinux",
    "almalinux": "almalinux", "raspbian": "raspberrypi", "manjaro": "manjaro",
    "pop": "popos", "nixos": "nixos", "kali": "kalilinux", "proxmox": "proxmox",
    "windows": "windows",
}
DEFAULT_DISTRO_LOGO = "linux"


def distro_logo(ids):
    if isinstance(ids, str):
        ids = ids.split()
    for ident in ids if isinstance(ids, list) else []:
        logo = DISTRO_LOGOS.get(str(ident).lower())
        if logo:
            return f"distros/{logo}.svg"
    return f"distros/{DEFAULT_DISTRO_LOGO}.svg"


def distro_logo_url(ids):
    return f"{IMAGES_URL_PREFIX}/{distro_logo(ids)}"


HUB_IDENTIFIER = "hub"

CONF_PAIRING_KEY = "pairing_key"

ISSUE_PENDING_DEVICES = "pending_devices"
ISSUE_DUPLICATE_AGENT = "duplicate_agent"

SIGNAL_NEW_ENTITY = "tuxd_new_entity_{domain}"
SIGNAL_REMOVE_ENTITY = "tuxd_remove_entity_{domain}"
SIGNAL_STATE_UPDATE = "tuxd_state_{unique_id}"
SIGNAL_HUB_STATS_UPDATE = "tuxd_hub_stats_update"
SIGNAL_LAST_SEEN_UPDATE = "tuxd_last_seen_{device_id}"
SIGNAL_DEVICE_APPROVED = "tuxd_device_approved"
SIGNAL_OFFLINE_UPDATE_URL_CHANGED = "tuxd_offline_update_url_changed"
SIGNAL_THRESHOLDS_CHANGED = "tuxd_thresholds_changed"
SIGNAL_ONLINE_TIMEOUT_CHANGED = "tuxd_online_timeout_changed"
SIGNAL_PROBLEM_DELAY_CHANGED = "tuxd_problem_delay_changed"
SIGNAL_LAST_SEEN_ENABLED_CHANGED = "tuxd_last_seen_enabled_changed"
SIGNAL_ONLINE_SENSORS_ENABLED_CHANGED = "tuxd_online_sensors_enabled_changed"
SIGNAL_DISABLED_DEVICES_CHANGED = "tuxd_disabled_devices_changed"
ONLINE_TIMEOUT_DEFAULT = 300
LAST_SEEN_UPDATE_INTERVAL_DEFAULT = 300
SIGNAL_LAST_SEEN_UPDATE_INTERVAL_CHANGED = "tuxd_last_seen_update_interval_changed"

THRESHOLD_METRICS = [
    ("cpu_load", "CPU Load", "mdi:cpu-64-bit", "%", 0, 100, 1, 90),
    ("memory_used_percent", "RAM Use", "mdi:memory", "%", 0, 100, 1, 90),
    ("network_in_out", "Network RX+TX", "mdi:lan", "Mbit/s", 0, 100000, 1, 100),
    ("iowait_pct", "IO Wait", "mdi:timer-sand", "%", 0, 100, 1, 20),
    ("storage_used_pct", "Root Storage Used", "mdi:harddisk", "%", 0, 100, 1, 90),
    ("load_avg_1m", "Load Average 1m", "mdi:gauge", None, 0, 1000, 0.1, 4),
    ("load_avg_5m", "Load Average 5m", "mdi:gauge", None, 0, 1000, 0.1, 4),
    ("load_avg_15m", "Load Average 15m", "mdi:gauge", None, 0, 1000, 0.1, 4),
]

THRESHOLD_SOURCES = {
    "storage_used_pct": ("disk_root_used_space", "storage_used_pct"),
}


def threshold_sources(key):
    return THRESHOLD_SOURCES.get(key, (key,))


WARNING_OBJECT_ID = "system_warning"
WARNING_REASON_OBJECT_ID = "system_warning_reason"
ERROR_OBJECT_ID = "system_error"
ERROR_REASON_OBJECT_ID = "system_error_reason"

OFFLINE_LEVELS = ("off", "warning", "error")
OFFLINE_REASON = "Agent is offline"

ALERT_CATEGORIES = tuple(
    (f"threshold_{key}", f"Threshold: {name}") for key, name, *_rest in THRESHOLD_METRICS
) + (
    ("offline", "Agent offline"),
    ("stacks", "Stacks (TugBoat, Docker)"),
    ("services", "Services (systemd, Windows)"),
    ("guests", "Proxmox guests"),
    ("disk", "Disks (root storage full, a failing drive)"),
    ("agent", "Agent problems (anything else the agent reports)"),
)
_SOURCE_CATEGORIES = {
    "tugboat_stacks": "stacks",
    "docker_stacks": "stacks",
    "systemd_services": "services",
    "windows_services": "services",
    "proxmox_guests": "guests",
    "root_full": "disk",
    "disk_failing": "disk",
}


def alert_category(source_key):
    return _SOURCE_CATEGORIES.get(source_key, "agent")

PLATFORMS = [
    "sensor",
    "binary_sensor",
    "number",
    "switch",
    "text",
    "button",
    "update",
    "select",
]
