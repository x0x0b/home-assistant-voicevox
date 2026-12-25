"""VOICEVOX 統合の通信テスト。実機やインターネット接続は不要。"""

from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, MagicMock

from homeassistant.exceptions import HomeAssistantError

from custom_components.voicevox.engine import Engine
from custom_components.voicevox.tts import VoicevoxTTS


def response(status=200, *, body=None, audio=b""):
    result = MagicMock()
    result.__aenter__.return_value = result
    result.status = status
    result.json = AsyncMock(return_value=body)
    result.read = AsyncMock(return_value=audio)
    return result


class VoicevoxTests(IsolatedAsyncioTestCase):
    def setUp(self):
        self.session = MagicMock()
        self.engine = Engine(self.session, "12345678-voicevox")
        entry = SimpleNamespace(entry_id="test", data={"voice": "3"})
        self.tts = VoicevoxTTS(self.engine, entry)

    async def test_voices(self):
        styles = [
            {"name": "通常", "id": 0, "type": "streaming_talk"},
            {"name": "小声", "id": 1, "type": "talk"},
            {"name": "歌唱", "id": 2, "type": "sing"},
        ]
        self.session.get.return_value = response(
            body=[{"name": "話者", "styles": styles}]
        )
        self.assertEqual(
            await self.engine.voices(), {"0": "話者（通常）", "1": "話者（小声）"}
        )

    async def test_speech(self):
        query = {"accent_phrases": [{}], "speedScale": 1.0}
        audio = b"RIFF" + bytes(4) + b"WAVE" + bytes(40)
        for options, expected in [({}, "3"), ({"voice": "0"}, "0")]:
            self.session.post.side_effect = [
                response(body=query),
                response(audio=audio),
            ]
            result = await self.tts.async_get_tts_audio("時刻は？", "ja", options)
            self.assertEqual(result, ("wav", audio))
            first, second = self.session.post.call_args_list[-2:]
            self.assertEqual(
                first.kwargs["params"], {"speaker": expected, "text": "時刻は？"}
            )
            self.assertEqual(second.kwargs["params"], {"speaker": expected})
            self.assertEqual(second.kwargs["json"], query)

    async def test_no_redirect_or_invalid_audio(self):
        self.session.post.return_value = response(307)
        with self.assertRaises(HomeAssistantError):
            await self.tts.async_get_tts_audio("テスト", "ja", {})
        self.session.post.assert_called_once()
        self.assertFalse(self.session.post.call_args.kwargs["allow_redirects"])

        self.session.post.side_effect = [
            response(body={"accent_phrases": [{}]}),
            response(audio=b"not audio"),
        ]
        with self.assertRaises(HomeAssistantError):
            await self.tts.async_get_tts_audio("テスト", "ja", {})
