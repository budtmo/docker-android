FROM budtmo/docker-android@sha256:99851f85a033a48da8c2cee48ef9a85d1bfad8dd84822f5bc62c01865ce5356f

USER root
RUN apt-get -qq update && apt-get -qq install -y --no-install-recommends xserver-xorg-core mesa-utils && rm -rf /var/lib/apt/lists/*
RUN apt-get -qq update && apt-get -qq install -y --no-install-recommends wmctrl && rm -rf /var/lib/apt/lists/*
COPY patch-runtime.py /tmp/patch-runtime.py
RUN python3 /tmp/patch-runtime.py /home/androidusr/docker-android/cli/src/device/emulator.py \
    && rm /tmp/patch-runtime.py \
    && install -d -m 0750 -o 1300 -g 1301 /home/androidusr/emulator /home/androidusr/.android
COPY start.py /opt/android-nvidia-start.py
ENTRYPOINT ["python3", "/opt/android-nvidia-start.py"]
CMD []
