#!/usr/bin/env bash
# Builds binder, which Android can't run without, as a module for the kernel
# this machine is running now. For a machine whose kernel leaves binder out but
# takes modules, such as a Fly machine. Needs root, and Ubuntu 24.04.
#
#   ./build-binder.sh /where/to/keep/it
#
# It leaves binder-<kernel>.ko there. The kernel's source is taken from
# kernel.org, and must be the same version as the running kernel: a module built
# for another one can crash the machine. Run on Fly's 6.12.124 only.
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
keep=${1:?say which folder to keep it in}
kernel=$(uname -r)
version=${kernel%%-*}
suffix=${kernel#"$version"}
made=$keep/binder-$kernel.ko
[ -e "$made" ] && { echo "Already built: $made"; exit 0; }
[ -r /proc/config.gz ] || { echo "This kernel doesn't show its settings, so binder can't be matched to it." >&2; exit 1; }

export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq gcc-11 make flex bison bc libelf-dev libssl-dev \
  dwarves curl xz-utils kmod python3 >/dev/null

mkdir -p "$keep"
work=$(mktemp -d "$keep/build.XXXXXX")
trap 'rm -rf "$work"' EXIT
cd "$work"
site=https://cdn.kernel.org/pub/linux/kernel/v${version%%.*}.x
file=linux-$version.tar.xz
curl -fsSLO "$site/$file"
curl -fsSL "$site/sha256sums.asc" | grep " $file\$" | sha256sum -c --quiet
tar xf "$file"
rm "$file"

tree=$work/linux-$version
build() { make -s -j"$(nproc)" -C "$tree" CC=gcc-11 HOSTCC=gcc-11 LOCALVERSION="$suffix" "$@"; }
zcat /proc/config.gz > "$tree/.config"
build olddefconfig
build modules_prepare

mkdir module
cp "$tree"/drivers/android/{binder,binder_alloc,binderfs}.c \
  "$tree"/drivers/android/*.h "$here"/{Makefile,deps.c,shim.h} module/
# Binder finds what it needs before anything else, and its two settings with the
# same name get different ones, because they're now in one module.
awk '{ print }
  /^static int __init binder_init\(void\)/ { inside = 1 }
  inside && /^$/ { print "\tret = binder_deps_init();\n\tif (ret)\n\t\treturn ret;\n"; inside = 0 }' \
  module/binder.c > module/new.c
{ echo 'int binder_deps_init(void);'; cat module/new.c; } > module/binder.c
rm module/new.c
sed -i 's/module_param_named(debug_mask, binder_alloc/module_param_named(alloc_debug_mask, binder_alloc/' \
  module/binder_alloc.c
grep -q binder_deps_init\(\) module/binder.c
# The kernel's list of exported names isn't published, so the build can only
# warn about them. The real check is loading it.
KBUILD_MODPOST_WARN=1 build M="$work/module" modules 2> warnings \
  || { cat warnings >&2; exit 1; }
cp module/binder_linux.ko "$made"
echo "Built: $made"
