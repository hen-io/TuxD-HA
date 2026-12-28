import time

from .const import DOMAIN


async def async_get_config_entry_diagnostics(hass, entry):
    hub = hass.data[DOMAIN][entry.entry_id]
    now = time.monotonic()

    def device(device_id):
        info = hub.devices.get(device_id) or {}
        seen, pinged = hub.device_last_seen.get(device_id), info.get("last_ping")
        return {
            "connected": bool(info),
            "disabled": device_id in hub.disabled_devices,
            "model": info.get("model"),
            "version": info.get("sw_version"),
            "last_seen": seen.isoformat() if seen else None,
            "seconds_since_ping": round(now - pinged, 1) if pinged else None,
            "entities": sum(1 for e in hub.entities.values() if e.get("device_id") == device_id),
            "problems": {
                e["object_id"]: sorted((e.get("attributes") or {}).get("sources") or {})
                for e in hub.entities.values()
                if e.get("device_id") == device_id and e.get("object_id") in ("system_error", "system_warning")
            },
            "lost_to_another_connection": len(hub._takeovers.get(device_id, [])),
        }

    return {
        "settings": {
            "online_timeout": hub.online_timeout,
            "last_seen_update_interval": hub.last_seen_update_interval,
            "last_seen_enabled": hub.last_seen_enabled,
            "online_sensors_enabled": hub.online_sensors_enabled,
            "master_password": hub.master_required(),
            "thresholds": hub.thresholds,
            "global_alerts": hub.global_alerts,
            "offline_alerts": hub.offline_alerts,
        },
        "agents": {device_id: device(device_id) for device_id in sorted(set(hub.device_keys) | set(hub.devices))},
        "waiting_for_approval": {
            device_id: {"kind": hub.pending_kind(device_id), "model": info.get("model"), "version": info.get("sw_version")}
            for device_id, info in hub.pending_devices.items()
        },
        "messages_not_understood": sorted(f"{device_id}: {kind}" for device_id, kind in hub._logged_failures),
    }
