"""接続先と話者の設定。"""

from typing import Any

import probatio

from homeassistant.config_entries import (
    SOURCE_RECONFIGURE,
    ConfigFlow,
    ConfigFlowResult,
)
from homeassistant.const import CONF_HOST
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from . import DOMAIN
from .engine import Engine, EngineError


class VoicevoxConfigFlow(ConfigFlow, domain=DOMAIN):
    _host = ""
    _voices: dict[str, str]

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors = {}
        if user_input is not None:
            self._host = user_input[CONF_HOST].strip().lower()
            try:
                engine = Engine(async_get_clientsession(self.hass), self._host)
                self._voices = await engine.voices()
            except ValueError:
                errors[CONF_HOST] = "invalid_host"
            except EngineError:
                errors["base"] = "cannot_connect"
            else:
                return await self.async_step_voice()

        return self.async_show_form(
            step_id="user",
            data_schema=probatio.Schema(
                {probatio.Required(CONF_HOST, default=self._host): str}
            ),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        self._host = self._get_reconfigure_entry().data[CONF_HOST]
        return await self.async_step_user(user_input)

    async def async_step_voice(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            data = {CONF_HOST: self._host, "voice": user_input["voice"]}
            if self.source == SOURCE_RECONFIGURE:
                return self.async_update_reload_and_abort(
                    self._get_reconfigure_entry(), data=data
                )
            return self.async_create_entry(title="VOICEVOX", data=data)

        return self.async_show_form(
            step_id="voice",
            data_schema=probatio.Schema(
                {probatio.Required("voice"): probatio.In(self._voices)}
            ),
        )
