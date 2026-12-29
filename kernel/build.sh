#!/usr/bin/env bash
# Build Arduino's kernel for the UNO Q with what Android in a container needs (android.config), as a Debian
# package. Runs on a Linux machine, not on the board and not on a Mac. Needs about 10 GB of disk.
#
#   kernel/build.sh FOLDER     work in FOLDER, and leave the package there
#
# It starts from the settings inside the kernel package Arduino ships, checked against the fingerprint below,
# and from the same commit of their source. Ubuntu 24.04 needs: gcc-14-aarch64-linux-gnu flex bison bc
# libssl-dev libelf-dev libdw-dev kmod rsync dpkg-dev debhelper
set -euo pipefail

SOURCE="https://github.com/arduino/linux-qcom"
COMMIT="f56a3e0c99c68925a954778910129f3ee6371849"
VERSION="7.2.11"
NAME="-arduino1-console1"   # its own name, so it sits beside Arduino's kernel and never replaces its files
SHIPPED="https://apt-repo.arduino.cc/pool/main/l/linux-upstream/linux-image-7.2.11-arduino1%2B_7.2.11-gf56a3e0c99c6-1_arm64.deb"
SHIPPED_SHA256="af4d2c3e5983160f8337b24e7663cdfc02b7a9865bc1eea3dad497b127fd76b3"

die() { printf '\nSTOP: %s\n' "$*" >&2; exit 1; }
[ $# = 1 ] || die "Say which folder to work in:  kernel/build.sh FOLDER"
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$1"; WORK="$(cd "$1" && pwd)"
SRC="$WORK/source"; OUT="$WORK/build"
MAKE=(make -s "-j$(nproc)" -C "$SRC" "O=$OUT" ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- CC=aarch64-linux-gnu-gcc-14 LOCALVERSION=)

mkdir -p "$SRC" "$OUT"
[ -d "$SRC/.git" ] || git -C "$SRC" init -q
[ "$(git -C "$SRC" rev-parse -q --verify HEAD || true)" = "$COMMIT" ] || {
  git -C "$SRC" fetch -q --depth 1 "$SOURCE" "$COMMIT"
  git -C "$SRC" checkout -q FETCH_HEAD
}

curl -fsSL -o "$WORK/shipped.deb" "$SHIPPED"
echo "$SHIPPED_SHA256  $WORK/shipped.deb" | sha256sum -c --quiet || die "Arduino's package isn't the one this was written for."
dpkg-deb --fsys-tarfile "$WORK/shipped.deb" | tar -xO --wildcards './boot/config-*' > "$WORK/shipped.config"

(cd "$OUT" && "$SRC/scripts/kconfig/merge_config.sh" -m -O "$OUT" "$WORK/shipped.config" "$HERE/android.config" >/dev/null)
"$SRC/scripts/config" --file "$OUT/.config" --set-str LOCALVERSION "$NAME"
"${MAKE[@]}" olddefconfig
while read -r line; do
  case "$line" in CONFIG_*) grep -qxF "$line" "$OUT/.config" || die "The kernel wouldn't take $line" ;; esac
done < "$HERE/android.config"

# Without the headers: the board doesn't need them, and they'd need Arm copies of this machine's libraries (-d
# skips the check for those).
"${MAKE[@]}" KDEB_PKGVERSION="$VERSION-1console1" DPKG_FLAGS=-d \
  DEB_BUILD_PROFILES="pkg.linux-upstream.nokernelheaders pkg.linux-upstream.nokerneldbg" bindeb-pkg
ls -l "$WORK"/linux-image-"$VERSION$NAME"_*.deb
