import json

from homeassistant.components.update import UpdateEntity, UpdateEntityFeature

from .const import DOMAIN, ENTITY_PICTURE_LOGO, distro_logo
from .picture import picture_url
from .entity import TuxdEntity, async_setup_dynamic_platform

_DOMAIN_KEY = "update"


async def async_setup_entry(hass, entry, async_add_entities):
    hub = hass.data[DOMAIN][entry.entry_id]
    async_setup_dynamic_platform(hass, entry, async_add_entities, _DOMAIN_KEY, TuxdUpdate, hub)


class TuxdUpdate(TuxdEntity, UpdateEntity):
    @property
    def _state_json(self):
        entry = self._entry
        raw = entry.get("state")
        if not isinstance(raw, str):
            return None
        cached = entry.get("_state_json")
        if cached is None or cached[0] is not raw:
            try:
                data = json.loads(raw)
            except ValueError:
                data = None
            cached = entry["_state_json"] = (raw, data if isinstance(data, dict) else None)
        return cached[1]

    async def async_update(self):
        await self.hub.async_check_updates(self._entry.get("device_id"))

    @property
    def supported_features(self):
        features = UpdateEntityFeature.PROGRESS
        if self._config.get("command_topic"):
            features |= UpdateEntityFeature.INSTALL
        if self._full_summary:
            features |= UpdateEntityFeature.RELEASE_NOTES
        return features

    @property
    def _full_summary(self):
        data = self._state_json
        summary = data.get("release_summary") if data is not None else None
        return summary if isinstance(summary, str) and summary.strip() else None

    @property
    def installed_version(self):
        data = self._state_json
        if data is not None:
            return data.get("installed_version")
        return None

    @property
    def latest_version(self):
        data = self._state_json
        if data is not None:
            return data.get("latest_version")
        raw = self._entry.get("state")
        return "update available" if raw == "ON" else self.installed_version

    @property
    def in_progress(self):
        data = self._state_json
        if data is not None:
            return bool(data.get("in_progress"))
        return False

    _SUMMARY_LIMIT = 255

    @property
    def release_summary(self):
        full = self._full_summary
        if full is None:
            return None
        body, sep, footer = full.rpartition("\n\n")
        footer = " ".join(footer.split()) if sep else ""
        if not sep:
            body = full
        if len(footer) > self._SUMMARY_LIMIT // 2:
            footer = footer[: self._SUMMARY_LIMIT // 2 - 1] + "…"
        suffix = f"\n\n{footer}" if footer else ""
        limit = self._SUMMARY_LIMIT - len(suffix)

        lines = [line for line in body.splitlines() if line.strip()]
        if not lines:
            return footer or None
        if len("\n".join(lines)) <= limit:
            return "\n".join(lines) + suffix
        kept, used = [], 0
        for i, line in enumerate(lines):
            tail = f"\n+{len(lines) - i} more (see release notes)"
            if used + len(line) + (1 if kept else 0) + len(tail) > limit:
                break
            used += len(line) + (1 if kept else 0)
            kept.append(line)
        if not kept:
            return lines[0][: limit - 1] + "…" + suffix
        return "\n".join(kept) + f"\n+{len(lines) - len(kept)} more (see release notes)" + suffix

    async def async_release_notes(self):
        return self._full_summary

    @property
    def release_url(self):
        data = self._state_json
        return data.get("release_url") if data is not None else None

    @property
    def device_class(self):
        return self._config.get("device_class")

    @property
    def entity_picture(self):
        object_id = self._entry.get("object_id") or ""
        if object_id.startswith("tugboat_stack_"):
            picture = (self._state_json or {}).get("entity_picture")
            return picture_url(self.hass, picture) if isinstance(picture, str) and picture.startswith(("https://", "http://", "data:image/")) else None
        if object_id.startswith(("docker_image_", "tugboat_image_")):
            return None
        if object_id == "host_update":
            distro = (self._state_json or {}).get("distro")
            if not distro and str((self._config.get("device") or {}).get("model") or "").startswith("TuxD-Win"):
                distro = ["windows"]
            return picture_url(self.hass, distro_logo(distro))
        return ENTITY_PICTURE_LOGO

    async def async_install(self, version, backup: bool, **kwargs) -> None:
        command_topic = self._config.get("command_topic")
        payload = self._config.get("payload_install", "INSTALL")
        self._send_command(command_topic, payload)
