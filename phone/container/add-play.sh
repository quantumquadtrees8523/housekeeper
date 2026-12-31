#!/usr/bin/env bash
# Makes a container image with Google Play in it, from redroid's and from the
# Android 12 system image Google publishes for its emulator. Needs root, Docker
# running, and about 7 GB of room while it works.
#
#   ./add-play.sh /where/to/work
#   PHONE_IMAGE=phone-play ./start.sh ...
#
# Google Play is Google's own software, under Google's terms, so the image stays
# on the machine that made it: don't publish it. The phone still says it's
# redroid. It isn't made to look like one Google has certified.
set -euo pipefail

room=${1:?say which folder to work in}
base=${PHONE_BASE:-redroid/redroid:12.0.0_64only-240527}
here=$(cd "$(dirname "$0")" && pwd)
# From https://dl.google.com/android/repository/sys-img/google_apis_playstore/sys-img2-3.xml
file=x86_64-31_r09.zip
sum=a80de967f445b3cf71803425f4e4b21b36e11d66
[ "$(uname -m)" = x86_64 ] || { echo "This is only written for Intel and AMD." >&2; exit 1; }

mkdir -p "$room"
work=$(mktemp -d "$room/play.XXXXXX")
tidy() {
  for name in system system_ext product; do
    ! mountpoint -q "$work/$name" || umount "$work/$name"
  done
  rm -rf "$work"
}
trap tidy EXIT
cd "$work"
curl -fsSLO "https://dl.google.com/android/repository/sys-img/google_apis_playstore/$file"
echo "$sum  $file" | sha1sum -c --quiet
unzip -q "$file" x86_64/system.img
rm "$file"
python3 "$here/super.py" x86_64/system.img .
rm x86_64/system.img
for name in system system_ext product; do
  mkdir "$name"
  mount -o ro,loop "$name.img" "$name"
done

# Only the store, what it stands on, and the lists of what they may do.
# Without their "oat" folders, which are compiled for Google's own image.
to=image/system
mkdir -p "$to"/etc/permissions "$to"/{product,system_ext}/priv-app \
  "$to"/system_ext/etc/permissions \
  "$to"/product/etc/{permissions,sysconfig,default-permissions}
cp -r product/priv-app/{Phonesky,PrebuiltGmsCore} "$to/product/priv-app/"
cp -r system_ext/priv-app/GoogleServicesFramework "$to/system_ext/priv-app/"
find image -name oat -type d -prune -exec rm -r {} +
cp product/etc/permissions/{privapp-permissions-google-p,split-permissions-google}.xml \
  "$to/product/etc/permissions/"
cp product/etc/sysconfig/{google,google-hiddenapi-package-whitelist,google-staged-installer-whitelist}.xml \
  "$to/product/etc/sysconfig/"
cp product/etc/default-permissions/default-permissions.xml \
  "$to/product/etc/default-permissions/"
cp system_ext/etc/permissions/privapp-permissions-google-se.xml \
  "$to/system_ext/etc/permissions/"
cp system/system/etc/permissions/privapp-permissions-google.xml \
  "$to/etc/permissions/"
chown -R 0:0 image
chmod -R u=rwX,go=rX image
printf 'FROM %s\nCOPY system /system\n' "$base" > image/Dockerfile
docker build -q -t "${PHONE_IMAGE:-phone-play}" image >/dev/null
echo "Made: ${PHONE_IMAGE:-phone-play}"
