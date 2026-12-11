#!/usr/bin/env bash
# make-srpm.sh NAME [VERSION] — скачать сорцы, вендорить зависимости, собрать SRPM.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
mkdir -p SPECS SOURCES SRPMS logs

NAME="$1"
VER="${2:-$(bin/api_ver.sh "$NAME")}"
if [ -z "$VER" ] || [ "$VER" = "null" ]; then
    echo "[SKIP] $NAME: апстрим-версия недоступна" | tee -a logs/make-srpm.log
    exit 2
fi

M=$(jq -c ".packages[] | select(.name==\"$NAME\")" pkgs.json)
HOST=$(echo "$M" | jq -r .host)
SLUG=$(echo "$M" | jq -r '.slug // ""')
PKGR=$(echo "$M" | jq -r '.pkg // .name')
TAGP=$(echo "$M" | jq -r '.tagp // ""')
TAG="$TAGP$VER"

ECO=$(echo "$M" | jq -r .eco)

# --- prebuilt: официальные release-ассеты (нет сборки из исходников) ---
if [ "$ECO" = "prebuilt" ]; then
    RUNDIR="logs/runs/$(date +%Y%m%d-%H%M%S)-$NAME"
    mkdir -p "$RUNDIR"
    exec > >(tee -a "$RUNDIR/full.log") 2>&1

    dl() { curl -fL --retry 5 --retry-all-errors --connect-timeout 20 --max-time 900 -o "$2" "$1"; }

    echo ">> [prebuilt] $NAME-$VER: официальные release-ассеты вместо сборки"
    FAIL2=0
    while IFS= read -r tmpl; do
        [ -z "$tmpl" ] && continue
        A=$(printf '%s' "$tmpl" | sed "s|%{version}|$VER|g")
        U="https://github.com/$SLUG/releases/download/$TAG/$A"
        if [ -f "SOURCES/$A" ]; then
            echo "  >> SOURCES/$A уже есть — закачка пропущена" >&2
        else
            echo "  >> качаю $U" >&2
            dl "$U" "SOURCES/$A.tmp" || { echo "[FAIL] $NAME: не удалось скачать $U" >&2; FAIL2=1; continue; }
            if dl "$U.sha512" "SOURCES/$A.sha512.tmp"; then
                mv "SOURCES/$A.sha512.tmp" "SOURCES/$A.sha512"
                mv "SOURCES/$A.tmp" "SOURCES/$A"
                if ! ( cd SOURCES && sha512sum -c "$A.sha512" ); then
                    echo "[FAIL] $NAME: sha512 не совпал для $A" >&2
                    FAIL2=1; rm -f "SOURCES/$A" "SOURCES/$A.sha512"; continue
                fi
            else
                # Апстрим не выкладывает .sha512 рядом с ассетом (Throne и подобные).
                # Берём эталон из самого GitHub API: поле digest релизного ассета.
                # Нет ни сайдкара, ни digest — считаем ассет непроверяемым и выходим.
                rm -f "SOURCES/$A.sha512.tmp"
                EXP=$(curl -fsSL -H "Accept: application/vnd.github+json" \
                        ${GITHUB_TOKEN:+-H "Authorization: Bearer $GITHUB_TOKEN"} \
                        "https://api.github.com/repos/$SLUG/releases/tags/$TAG" \
                      | jq -r --arg a "$A" '.assets[]? | select(.name==$a) | .digest // empty' \
                      | sed 's/^sha256://')
                if [ -z "$EXP" ]; then
                    echo "[FAIL] $NAME: для $A нет ни .sha512, ни digest в API" >&2
                    FAIL2=1; rm -f "SOURCES/$A.tmp"; continue
                fi
                GOT=$(sha256sum "SOURCES/$A.tmp" | cut -d' ' -f1)
                if [ "$EXP" != "$GOT" ]; then
                    echo "[FAIL] $NAME: sha256 не совпал для $A (ожидался $EXP, получен $GOT)" >&2
                    FAIL2=1; rm -f "SOURCES/$A.tmp"; continue
                fi
                echo "  >> $A проверен по digest из GitHub API: sha256:$GOT" >&2
                mv "SOURCES/$A.tmp" "SOURCES/$A"
            fi
        fi
    done <<< "$(echo "$M" | jq -r '.assets // {} | to_entries[] | .value')"
    [ "$FAIL2" -eq 0 ] || { echo "[SKIP] $NAME: ассеты недоступны/некорректны" | tee -a logs/make-srpm.log; exit 2; }

    bin/gen_specs.py "$NAME" "$VER" > "SPECS/$NAME.spec"
    rpmbuild -bs --define "_topdir $ROOT" "SPECS/$NAME.spec"
    echo "[OK] SRPMS/ содержит свежий $NAME-$VER src.rpm (prebuilt: $(echo "$M" | jq -c '.assets'))"
    exit 0
fi

SRC="SOURCES/$NAME-$VER.tar.gz"

src_url() {
    case "$HOST" in
    github)   echo "https://github.com/$SLUG/archive/$TAG.tar.gz" ;;
    codeberg) echo "https://codeberg.org/$SLUG/archive/$TAG.tar.gz" ;;
    gitlab)   echo "https://gitlab.com/$SLUG/-/archive/$TAG/$NAME-$TAG.tar.gz" ;;
    npm)      echo "https://registry.npmjs.org/$PKGR/-/$PKGR-$VER.tgz" ;;
    pypi)     curl -sfL "https://pypi.org/pypi/$PKGR/json" | jq -r '(.urls[] | select(.packagetype=="sdist") | .url)' ;;
    web)      echo "$(echo "$M" | jq -r '.url' | sed "s/{version}/$VER/g")" ;;
    esac
}

if [ ! -f "$SRC" ]; then
    # апстримы маркируют теги по-разному (v1.2 / 1.2) — пробуем оба варианта
    # версия могла быть санитизирована (~ вместо -) — пробуем и оригинальный вид
    RAWVER="$(printf "%s" "$VER" | tr "~" "-")"
    CANDS="$TAGP$VER"
    [ "$RAWVER" != "$VER" ] && CANDS="$CANDS $TAGP$RAWVER"
    [ "$TAGP$VER" != "$VER" ] && CANDS="$CANDS $VER"
    [ -n "$TAGP" ] && CANDS="$CANDS $RAWVER"
    CANDS="$CANDS v$VER v$RAWVER"   # часть репо тегирует с v при любом tagp
    # для commit-fallback репозиториев качаем по короткому SHA
    if [ "$(echo "$M" | jq -r '.fallback // ""')" = "commit" ]; then
        CANDS="$CANDS ${VER##*.} $TAGP${VER##*.}"
    fi
    VALID() { tar tzf "$1" >/dev/null 2>&1; }
    OK=""
    for T in $CANDS; do
        TAG="$T"
        U="$(src_url)"
        # резервный источник для github: codeload-эндпоинт
        ALT=""
        [ "$HOST" = "github" ] && ALT="https://codeload.github.com/$SLUG/tar.gz/refs/tags/$T"
        MIR="$(echo "$M" | jq -r '.mirror // ""' | sed "s/{version}/$VER/g; s/{tag}/$T/g")"
        echo ">> качаю $U" >&2
        if command -v aria2c >/dev/null; then
            { aria2c -x8 -s8 -k1M --max-tries=5 --retry-wait=3 \
                   --connect-timeout=20 --timeout=60 \
                   -d "$(dirname "$SRC")" -o "$(basename "$SRC").tmp" "$U" \
                || { [ -n "$ALT" ] && aria2c -x8 -s8 -d "$(dirname "$SRC")" \
                     -o "$(basename "$SRC").tmp" "$ALT"; } \
                || { [ -n "${MIR%%""}" ] && [ "$MIR" != "" ] && aria2c -x8 -s8 \
                     -d "$(dirname "$SRC")" -o "$(basename "$SRC").tmp" "$MIR"; }; } \
                && VALID "$SRC.tmp" && mv "$SRC.tmp" "$SRC" && OK=1 && break
            rm -f "$SRC.tmp" "$SRC.tmp.aria2"
        else
            if curl -fL --http1.1 --retry 5 --retry-all-errors \
                    --connect-timeout 20 --max-time 900 -C - \
                    -o "$SRC.tmp" "$U"; then
                VALID "$SRC.tmp" && { mv "$SRC.tmp" "$SRC"; OK=1; break; }
            fi
            rm -f "$SRC.tmp"
            [ -n "$ALT" ] && curl -fL --retry 3 -o "$SRC.tmp" "$ALT" \
                && VALID "$SRC.tmp" && { mv "$SRC.tmp" "$SRC"; OK=1; break; }
            rm -f "$SRC.tmp"
        fi
    done
    # --- авто-поиск переехавшего репозитория ---
    if [ -z "$OK" ] && [ "$HOST" = "github" ]; then
        AUTH=""; [ -n "${GITHUB_TOKEN:-}" ] && AUTH="-H \"Authorization: Bearer $GITHUB_TOKEN\""
        LOC=$(curl -sI --max-time 15 $AUTH "https://github.com/$SLUG" \
              | awk 'tolower($1)=="location:"{gsub("\\r","");print $2}' | head -1)
        if [ -n "$LOC" ]; then
            NEWSLUG=${LOC#*github.com/}; NEWSLUG=${NEWSLUG%%/*}/${LOC##*/}
            NEWSLUG=$(echo "$NEWSLUG" | sed 's|\.git$||; s|/$||' | tr -cd 'A-Za-z0-9./_-')
            if [ -n "$NEWSLUG" ] && [ "$NEWSLUG" != "$SLUG" ]; then
                echo "[MOVE] $NAME: $SLUG -> $NEWSLUG (редирект GitHub — применяю автоматически)" \
                    | tee -a logs/move-suggestions.log
                python3 - "$NAME" "$NEWSLUG" <<'PY'
import json,sys
p=json.load(open("pkgs.json")); n,ns=sys.argv[1],sys.argv[2]
for x in p["packages"]:
    if x["name"]==n: x["slug"]=ns
json.dump(p,open("pkgs.json","w"),ensure_ascii=False,indent=1)
PY
                st=$(jq -r --arg n "$NAME" '.[$n].ver // ""' state/state.json 2>/dev/null)
                exec "$0" "$NAME" "$VER"      # повтор с новым slug
            fi
        else
            {
            echo "[HUMAN] $NAME: $SLUG недоступен, редиректа нет. Кандидаты по поиску:"
            curl -s --max-time 20 ${AUTH:+-H "Authorization: Bearer $GITHUB_TOKEN"} \
              "https://api.github.com/search/repositories?q=$(printf '%s' "${SLUG##*/}" | jq -sRr @uri)+in:name&sort=stars&per_page=3" \
              | jq -r '.items[]? | "   \(.full_name) ★\(.stargazers_count)"'
            } >> logs/move-suggestions.log 2>&1
        fi
    fi
    [ -n "$OK" ] || { echo "[SKIP] $NAME: сорцы недоступны (404/сеть)" | tee -a logs/make-srpm.log; exit 2; }
fi

extract() {  # extract SRC -> tmpdir (срезаем верхний каталог)
    local d; d=$(mktemp -d "${TMPDIR:-/tmp}/vend-XXXXXX")
    local top; top=$(tar tzf "$1" | head -1 | cut -d/ -f1)
    tar xzf "$1" -C "$d" && mv "$d/$top" "${d}_x" && rm -rf "$d" && mv "${d}_x" "$d"
    echo "$d"
}

RUNDIR="logs/runs/$(date +%Y%m%d-%H%M%S)-$NAME"
mkdir -p "$RUNDIR"
exec > >(tee -a "$RUNDIR/full.log") 2>&1

VT=""; CONF=""
[ "$ECO" = "cargo" ] && VT="SOURCES/$NAME-vendor-$VER.tar.gz" && CONF="SOURCES/$NAME-cargo-gitconf-$VER.toml"
[ "$ECO" = "go" ] || [ "$ECO" = "npm" ] && VT="SOURCES/$NAME-node-vendor-$VER.tar.gz"
if [ -n "$VT" ] && [ -f "$VT" ]; then
    echo ">> $VT уже существует — вендоринг пропущен" >&2
    [ -n "$CONF" ] && [ -f "$CONF" ] && export CANDY_CARGO_GITCONF="$CONF"
else
case "$ECO" in
cargo)
    D=$(extract "$SRC")
    # обновление крейтов по .cargo_update в pkgs.json (например, из-за OpenSSL 4.0)
    mapfile -t CU < <(echo "$M" | jq -r '.cargo_update // [] | .[]')
    if [ "${#CU[@]}" -gt 0 ]; then
        ARGS=(); for c in "${CU[@]}"; do ARGS+=(-p "$c"); done
        (cd "$D" && cargo update "${ARGS[@]}" >/dev/null)
        # Cargo.lock должен совпадать с vendor-тарболом -> перепаковать Source0
        TOPO=$(tar tzf "$SRC" 2>/dev/null | sed -n '1s#/.*##p')
        RT=$(mktemp -d "${TMPDIR:-/tmp}/lock-XXXXXX")
        mkdir -p "$RT/$TOPO"
        cp -a "$D/." "$RT/$TOPO/"
        tar -C "$RT" -czf "$SRC" "$TOPO"
        rm -rf "$RT"
    fi
    # stdout cargo vendor = конфиг source-replacement; git-зависимости (git+)
    # иначе не доезжают: %cargo_prep пишет .cargo/config.toml только под crates.io
    VCFG=$(mktemp "${TMPDIR:-/tmp}/vendcfg-XXXXXX")
    (cd "$D" && cargo vendor vendor > "$VCFG")
    awk '/^\[source\."git\+/{p=1} /^\[/{if ($0 !~ /^\[source\."git\+/) p=0} p' "$VCFG" > "$CONF" || true
    [ -s "$CONF" ] || rm -f "$CONF"
    [ -f "$CONF" ] && export CANDY_CARGO_GITCONF="$CONF"
    rm -f "$VCFG"
    tar -C "$D" -czf "SOURCES/$NAME-vendor-$VER.tar.gz" vendor
    rm -rf "$D" ;;
go)
    command -v go >/dev/null || { echo "нужен go: sudo dnf install golang"; exit 3; }
    D=$(extract "$SRC")
    # Fedora's packaged Go may default to GOTOOLCHAIN=local.  New upstream
    # modules (for example doggo 1.4.2: go >= 1.27.3) must be allowed to fetch
    # their declared toolchain while materialising the immutable vendor tree.
    (cd "$D" && GOTOOLCHAIN=auto GOFLAGS= go mod vendor)
    tar -C "$D" -czf "SOURCES/$NAME-node-vendor-$VER.tar.gz" vendor
    rm -rf "$D" ;;
npm)
    D=$(extract "$SRC")
    if [ -f "$D/package-lock.json" ]; then
        (cd "$D" && npm ci --omit=dev) || (cd "$D" && npm install --omit=dev)
    else
        (cd "$D" && npm install --omit=dev)
    fi
    # pure и подобные: 0 prod-зависимостей → npm не создаёт node_modules вовсе
    mkdir -p "$D/node_modules"
    tar -C "$D" -czf "SOURCES/$NAME-node-vendor-$VER.tar.gz" node_modules
    rm -rf "$D" ;;
cabal)
    command -v cabal >/dev/null || { echo "нужен cabal: sudo dnf install cabal-install"; exit 3; }
    D=$(extract "$SRC")
    (cd "$D" && CABAL_DIR="$TMPDIR/cabal-home" cabal v2-build --offline >/dev/null 2>&1 || true)
    (cd "$D" && cabal v2-freeze >/dev/null 2>&1 || true)
    tar -C "$D" -czf "SOURCES/$NAME-node-vendor-$VER.tar.gz" $(ls -d "$D"/cabal.project.freeze "$D"/dist-newstyle 2>/dev/null | sed 's|^'"$D"'/||') 2>/dev/null || true
    rm -rf "$D" ;;
esac
fi

# список файлов тарбола -> файл (не env: у musikcube тысячный лист ломал E2BIG)
FL="$RUNDIR/filelist.txt"
tar tzf "$SRC" 2>/dev/null | sed "s|^[^/]*/||" | grep -vE "^$" > "$FL" || true
export CANDY_FILELIST_PATH="$FL"

# автодетект верхнего каталога тарбола
if TD=$(tar tzf "$SRC" 2>/dev/null | head -1 | cut -d/ -f1); [ -n "${TD:-}" ] && [ "${TD:-x}" != "$SRC" ]; then
    export CANDY_TOPDIR="$TD"
fi

bin/gen_specs.py "$NAME" "$VER" > "SPECS/$NAME.spec"
rpmbuild -bs --define "_topdir $ROOT" "SPECS/$NAME.spec"
echo "[OK] SRPMS/ содержит свежий $NAME-$VER src.rpm"
