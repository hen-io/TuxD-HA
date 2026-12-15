import voluptuous as vol

from homeassistant.components.repairs import RepairsFlow
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv

from .config_flow import approval_summary
from .const import DOMAIN


class TuxdPendingDevicesRepairFlow(RepairsFlow):

    async def async_step_init(self, user_input=None):
        return await self.async_step_confirm()

    async def async_step_confirm(self, user_input=None):
        hub = self.hass.data[DOMAIN][self.data["entry_id"]]

        if user_input is not None:
            approve = list(user_input.get("approve") or [])
            issued, joined = await hub.approve_devices(approve)
            for device_id in user_input.get("reject") or []:
                if device_id not in approve:
                    await hub.reject_device(device_id)
            if issued or joined:
                return await self.async_step_issued(issued=issued, joined=joined)
            return self.async_create_entry(data={})

        choices = {device_id: hub.pending_label(device_id) for device_id in sorted(hub.pending_devices)}
        schema = vol.Schema({
            vol.Optional("approve", default=[]): cv.multi_select(choices),
            vol.Optional("reject", default=[]): cv.multi_select(choices),
        })
        return self.async_show_form(step_id="confirm", data_schema=schema)

    async def async_step_issued(self, user_input=None, issued=None, joined=None):
        if issued is not None:
            self._issued = (issued, list(joined or []))
        if user_input is not None:
            return self.async_create_entry(data={})
        return self.async_show_form(
            step_id="issued",
            data_schema=vol.Schema({}),
            description_placeholders={"summary": approval_summary(*self._issued)},
        )


async def async_create_fix_flow(hass: HomeAssistant, issue_id: str, data: dict | None) -> RepairsFlow:
    return TuxdPendingDevicesRepairFlow()
