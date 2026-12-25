#!/usr/bin/env bash
set -euo pipefail

for file in repository.yaml voicevox/{config,translations/*}.yaml .github/actionlint.yaml .github/{dependabot,workflows/*}.yml; do
  yq -e 'tag == "!!map"' "$file" >/dev/null
done
yq -e '.name and .url' repository.yaml >/dev/null
for file in voicevox/translations/{en,ja}.yaml; do
  yq -e '.configuration.VV_CPU_NUM_THREADS.name and .network."50021/tcp"' "$file" >/dev/null
done
config=$(yq -o=json voicevox/config.yaml)
# 使用する Supervisor 設定に絞る。新たな権限やマウントは明示的な再検討が必要。
jq -e '
  (keys - ["name","version","slug","description","url","arch","startup","boot",
           "image","legacy","ports","environment","options","schema"] == []) and
  ([.name,.description] | all(type == "string" and length > 0)) and
  .slug == "voicevox" and (.version | test("^[0-9]+[.][0-9]+[.][0-9]+$")) and
  (.arch | sort) == ["aarch64","amd64"] and .startup == "services" and
  .boot == "auto" and .legacy == true and .ports == {"50021/tcp":null} and
  .image == "ghcr.io/voicevox/voicevox_engine" and
  .environment == {"VV_DISABLE_MUTABLE_API":"1"} and
  .options == {"VV_CPU_NUM_THREADS":0} and .schema == {"VV_CPU_NUM_THREADS":"int(0,64)"}
' <<<"$config" >/dev/null
version=$(jq -r .version <<<"$config")
image=$(jq -r .image <<<"$config")
repo=${image#ghcr.io/}
lock=.github/digests.json
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
fetch() {
  curl -fsSL --retry 3 --max-time 60 "$@"
}
token=$(fetch "https://ghcr.io/token?scope=repository:$repo:pull&service=ghcr.io" | jq -er .token)
verify_manifest() {
  local expected actual
  expected=$(jq -er --arg key "$1" '.[$key]' "$lock")
  fetch -H "Authorization: Bearer $token" \
    -H 'Accept: application/vnd.docker.distribution.manifest.list.v2+json, application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.v2+json, application/vnd.oci.image.manifest.v1+json' \
    "https://ghcr.io/v2/$repo/manifests/$2" -o "$tmp/$1"
  actual="sha256:$(shasum -a 256 "$tmp/$1" | cut -d ' ' -f 1)"
  echo "$1 $actual"
  [[ "$actual" == "$expected" ]] || { echo "digest 不一致 (期待値 $expected)" >&2; exit 1; }
}
verify_manifest index "$version"
for arch in amd64 arm64; do
  digest=$(jq -er --arg arch "$arch" '
    [.manifests[] | select(.platform.os == "linux" and .platform.architecture == $arch)]
    | select(length == 1) | .[0].digest | select(test("^sha256:[0-9a-f]{64}$"))
  ' "$tmp/index")
  verify_manifest "$arch" "$digest"
done

if [[ ${GITHUB_EVENT_NAME:-} == schedule ]]; then
  release=$(fetch https://api.github.com/repos/VOICEVOX/voicevox_engine/releases/latest |
    jq -er 'select(.prerelease == false and .draft == false) | .tag_name | select(test("^[0-9]+[.][0-9]+[.][0-9]+$"))')
  if [[ "$release" != "$version" ]]; then
    echo "::warning::VOICEVOX Engine の安定版 $release を確認してください"
    echo "VOICEVOX Engine 安定版 $release（現在 $version）" >> "$GITHUB_STEP_SUMMARY"
  fi
fi
