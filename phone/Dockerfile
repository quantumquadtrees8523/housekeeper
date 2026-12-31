# The house's phone: Android's emulator and the service that Console's agent uses it through.
# The computer it runs on needs KVM (/dev/kvm) and an Intel or AMD processor.
#
#   IMAGE=aosp   Android as Google publishes its source. Open source, and no app store.
#   IMAGE=play   Android with Google Play. The emulator is the same; the system is Google's own.
#
# Building downloads both from Google, under the terms at https://developer.android.com/studio/terms.
# Don't publish the built image: those terms don't let it be handed on.
FROM ubuntu:24.04
ARG IMAGE=aosp
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl unzip python3 tini \
      libc++1 libdbus-1-3 libdrm2 libfontconfig1 libgbm1 libgl1 libnss3 libpulse0 libx11-6 libx11-xcb1 \
      libxcb1 libxcomposite1 libxcursor1 libxdamage1 libxi6 libxkbcommon0 libxkbfile1 libxrandr2 libxtst6 \
 && rm -rf /var/lib/apt/lists/*
COPY fetch.sh /tmp/fetch.sh
RUN bash /tmp/fetch.sh "$IMAGE" /opt/android && rm /tmp/fetch.sh
# Ubuntu's own first user has this number, and the token file is made for it.
RUN userdel --remove ubuntu 2>/dev/null; useradd --create-home --uid 1000 phone && install -d -o phone /data
COPY console_phone /opt/phone/console_phone
COPY start.sh /opt/phone/start.sh
USER phone
ENV ANDROID_SDK_ROOT=/opt/android ANDROID_HOME=/opt/android PATH=/opt/android/platform-tools:/opt/android/emulator:/usr/bin:/bin
VOLUME /data
EXPOSE 8790
# A phone takes a minute or two to start, and longer the first time.
HEALTHCHECK --interval=30s --timeout=5s --start-period=5m CMD curl -fsS http://127.0.0.1:8790/health
ENTRYPOINT ["tini", "--", "bash", "/opt/phone/start.sh"]
