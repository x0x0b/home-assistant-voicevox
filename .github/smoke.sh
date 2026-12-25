#!/usr/bin/env bash
set -euo pipefail

version=$(yq -r .version voicevox/config.yaml)
mutable=$(yq -r .environment.VV_DISABLE_MUTABLE_API voicevox/config.yaml)
tmp=$(mktemp -d)
name=voicevox-${tmp##*.}
cleanup() {
  local cid=""
  if [[ -s "$tmp/cid" ]]; then cid=$(cat "$tmp/cid"); fi
  rm -rf "$tmp"
  if [[ -n "$cid" ]]; then docker rm -f "$cid" >/dev/null; fi
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
docker run -d --pull never --init --cidfile "$tmp/cid" --name "$name" -p 127.0.0.1::50021 \
  -e VV_CPU_NUM_THREADS=1 -e "VV_DISABLE_MUTABLE_API=$mutable" "$IMAGE"
base="http://$(docker port "$name" 50021/tcp)"
api() {
  curl -fsS --max-time 90 "$@"
}
curl -fsS --max-time 5 --retry 60 --retry-delay 2 --retry-all-errors --retry-max-time 120 \
  "$base/version" | jq -e --arg version "$version" '. == $version'
# 引数なしなので設定が誤っていても辞書の書き込みは発生しない。
status=$(curl -sS --max-time 10 -o /dev/null -w '%{http_code}' -X POST "$base/user_dict_word")
[[ "$status" == 403 ]]
api "$base/speakers" | jq -e 'any(.[].styles[]; .id == 3)'
api -X POST -G --data-urlencode 'text=こんにちは。' --data-urlencode speaker=3 \
  "$base/audio_query" -o "$tmp/query.json"
jq -e '.accent_phrases | length > 0' "$tmp/query.json"
api -H 'Content-Type: application/json' --data-binary "@$tmp/query.json" \
  "$base/synthesis?speaker=3" -o "$tmp/test.wav"
python3 - "$tmp/test.wav" <<'PY'
import struct
import sys
import wave

with wave.open(sys.argv[1], "rb") as wav:
    frames = wav.getnframes()
    data = wav.readframes(frames)
    if (wav.getsampwidth() != 2 or wav.getnchannels() != 1
            or frames < wav.getframerate() / 10 or len(data) != frames * 2):
        sys.exit("不正または短すぎる WAV")
    if not any(abs(sample) > 32 for sample, in struct.iter_unpack("<h", data)):
        sys.exit("無音の WAV")
PY
docker stop -t 30 "$name"
code=$(docker inspect -f '{{.State.ExitCode}}' "$name")
# SIGTERM で終了した場合も許容し、強制終了 (137) は失敗させる。
[[ "$code" == 0 || "$code" == 143 ]]
