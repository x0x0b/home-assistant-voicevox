"""VOICEVOX の日本語 TTS エンティティ。"""

from typing import Any

from homeassistant.components.tts import TextToSpeechEntity, TtsAudioType
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import DOMAIN
from .engine import Engine, EngineError


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    engine = Engine(async_get_clientsession(hass), entry.data[CONF_HOST])
    async_add_entities([VoicevoxTTS(engine, entry)])


class VoicevoxTTS(TextToSpeechEntity):
    _attr_name = "VOICEVOX"
    _attr_default_language = "ja"
    _attr_supported_languages = ["ja"]
    _attr_supported_options = ["voice"]

    def __init__(self, engine: Engine, entry: ConfigEntry) -> None:
        self._engine = engine
        self._attr_unique_id = entry.entry_id
        # 話者をキャッシュキーに含め、変更前の音声の再生を防ぐ。
        self._attr_default_options = {"voice": entry.data["voice"]}

    async def async_get_tts_audio(
        self, message: str, language: str, options: dict[str, Any]
    ) -> TtsAudioType:
        voice = str(options.get("voice", self._attr_default_options["voice"]))
        try:
            return "wav", await self._engine.synthesize(message, voice)
        except EngineError:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="synthesis_failed"
            ) from None
