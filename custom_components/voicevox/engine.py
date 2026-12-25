"""HAOS 内の VOICEVOX Engine との通信。"""

import asyncio
import re

from aiohttp import ClientError, ClientSession


class EngineError(Exception):
    """Engine への接続失敗または不正な応答。"""


class Engine:
    def __init__(self, session: ClientSession, host: str) -> None:
        # HAOS 内部のホスト名だけを受け付ける。URL やポートは指定させない。
        if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", host):
            raise ValueError
        self.session = session
        self.url = f"http://{host}:50021"

    async def voices(self) -> dict[str, str]:
        try:
            async with (
                asyncio.timeout(10),
                self.session.get(
                    f"{self.url}/speakers", allow_redirects=False
                ) as response,
            ):
                if response.status != 200:
                    raise EngineError
                speakers = await response.json()
            voices = {
                str(style["id"]): f"{speaker['name']}（{style['name']}）"
                for speaker in speakers
                for style in speaker["styles"]
                if style.get("type", "talk") in ("talk", "streaming_talk")
            }
        except (
            ClientError,
            TimeoutError,
            ValueError,
            KeyError,
            TypeError,
            AttributeError,
        ):
            raise EngineError from None
        if not voices:
            raise EngineError
        return voices

    async def synthesize(self, message: str, voice: str) -> bytes:
        try:
            async with asyncio.timeout(60):
                async with self.session.post(
                    f"{self.url}/audio_query",
                    params={"speaker": voice, "text": message},
                    allow_redirects=False,
                ) as response:
                    if response.status != 200:
                        raise EngineError
                    query = await response.json()
                    if not isinstance(query, dict) or "accent_phrases" not in query:
                        raise EngineError

                async with self.session.post(
                    f"{self.url}/synthesis",
                    params={"speaker": voice},
                    json=query,
                    allow_redirects=False,
                ) as response:
                    if response.status != 200:
                        raise EngineError
                    audio = await response.read()
        except (ClientError, TimeoutError, ValueError):
            # 例外の URL に読み上げ文が含まれるためログに渡さない。
            raise EngineError from None
        if len(audio) <= 44 or audio[:4] != b"RIFF" or audio[8:12] != b"WAVE":
            raise EngineError
        return audio
