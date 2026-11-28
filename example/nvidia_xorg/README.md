# NVIDIA GPU with noVNC

This example runs Docker-Android 14 with KVM, NVIDIA-backed OpenGL ES and Vulkan, and an interactive noVNC display. It is an opt-in derived image based on a pinned Docker-Android image.

## Requirements

- Ubuntu x86-64 with Docker Compose, Python 3 and `/dev/kvm`.
- A working NVIDIA driver with its matching user-space libraries and Xorg modules. The example finds the selected device with `nvidia-smi` and expects the Ubuntu driver package layout.
- Local access to the Docker host. noVNC listens on host loopback.

The derived image adds `xserver-xorg-core`, `mesa-utils`, and `wmctrl`. Xorg provides an isolated, headless X server backed by the host's NVIDIA driver. `glxinfo`, from `mesa-utils`, verifies the renderer at startup. `wmctrl` moves the emulator window into the virtual display if Qt places it outside the screen. The matching proprietary NVIDIA modules and libraries are mounted read-only from the host.

## Run

From this directory:

```sh
python3 compose.py --gpu 0 up
python3 compose.py ps
```

Open [noVNC](http://127.0.0.1:6080/vnc.html?autoconnect=1&resize=scale). Set `ANDROID_NVIDIA_WEB_PORT` before launching to use a different host port. The Android data and ADB profile are stored in named volumes. ADB is accessible through `docker compose exec` inside the container.

```sh
python3 compose.py stop
```

## Verify

The browser smoke test requires Chrome, Pillow, and Playwright. For example, with uv:

```sh
uv run --no-project --with pillow --with playwright python verify.py
```

The check verifies NVIDIA in SurfaceFlinger's OpenGL ES renderer and Android's Vulkan device list, checks that the guest screenshot contains real image data, and opens Android Settings to verify that the noVNC canvas updates. Supply `--port` when overriding the web port.

## Rendering path

The documented NVIDIA path sets ANGLE's Vulkan backend and launches with `-no-window`. On the tested GTX 970 the GPU was selected, but gfxstream's desktop GLSL failed in the OpenGL ES path and Android's own screenshots were all black. Removing `-no-window` alone produced the same result.

This example gives gfxstream native desktop OpenGL contexts on NVIDIA Xorg. It retains the emulator window and lets x11vnc capture it. x11vnc uses `-noshm` because it runs as the application user while the X server starts as root. This can increase capture overhead. The launcher drops privileges before starting the Android and VNC processes.
