"""Start an isolated headless NVIDIA Xorg display and the unprivileged Android launcher."""

from pathlib import Path
import fcntl
import os
import re
import signal
import subprocess
import time

XORG_CONFIG = '''
Section "Files"
    ModulePath "/opt/android-nvidia/xorg"
    ModulePath "/usr/lib/xorg/modules"
EndSection
Section "ServerFlags"
    Option "AutoAddDevices" "False"
    Option "AutoEnableDevices" "False"
    Option "AutoAddGPU" "False"
EndSection
Section "Device"
    Identifier "NVIDIA"
    Driver "nvidia"
    BusID "%s"
    Option "AllowEmptyInitialConfiguration" "True"
    Option "UseDisplayDevice" "None"
EndSection
Section "Screen"
    Identifier "Android virtual screen"
    Device "NVIDIA"
    DefaultDepth 24
    SubSection "Display"
        Depth 24
        Virtual %s
    EndSubSection
EndSection
'''


def stop(process, timeout):
    if process is None or process.poll() is not None:
        return
    process.terminate()
    try:
        process.wait(timeout)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


def place_emulator(env, screen_width, screen_height):
    windows = subprocess.run(['wmctrl', '-lG'], env=env, capture_output=True, text=True, timeout=3)
    for line in windows.stdout.splitlines():
        fields = line.split(None, 7)
        if len(fields) != 8 or not fields[7].startswith('Android Emulator -'):
            continue
        window = fields[0]
        x, y, width, height = map(int, fields[2:6])
        if x < 0 or y < 0 or x + width > screen_width or y + height > screen_height:
            left = max(0, (screen_width - width - 60) // 2)
            top = max(0, (screen_height - height) // 2)
            subprocess.run(['wmctrl', '-ir', window, '-e', f'0,{left},{top},-1,-1'],
                           env=env, timeout=3, check=True)
        return True
    return False


def run():
    bus = os.environ['ANDROID_NVIDIA_BUS_ID']
    dimensions = os.environ['SCREEN_WIDTH'] + ' ' + os.environ['SCREEN_HEIGHT']
    if not re.fullmatch(r'PCI:\d+:\d+:\d+', bus) or not re.fullmatch(r'\d+ \d+', dimensions):
        raise ValueError('Invalid NVIDIA virtual display configuration')
    screen_width, screen_height = map(int, dimensions.split())
    groups = os.environ['ANDROID_NVIDIA_GROUPS'].split(',')
    if not all(group.isdecimal() for group in groups):
        raise ValueError('Invalid Android device groups')
    config = Path('/tmp/android-nvidia-xorg.conf')
    config.write_text(XORG_CONFIG % (bus, dimensions))
    env = dict(os.environ, DISPLAY=':0', HOME='/home/androidusr')
    requested_stop = False

    def signal_stop(_signum, _frame):
        nonlocal requested_stop
        requested_stop = True

    for name in (signal.SIGTERM, signal.SIGINT):
        signal.signal(name, signal_stop)
    xorg = subprocess.Popen(['/usr/lib/xorg/Xorg', env['DISPLAY'], '-noreset', '-nolisten', 'tcp',
                             '-sharevts', '-novtswitch', '-ac', '-isolateDevice', bus,
                             '-config', str(config), '-logfile', '/tmp/android-nvidia-xorg.log'], env=env)
    app = None
    unprivileged = ['setpriv', '--reuid=1300', '--regid=1301', '--groups=' + ','.join(groups)]
    try:
        for _ in range(40):
            if requested_stop:
                return 0
            if xorg.poll() is not None:
                raise RuntimeError('NVIDIA Xorg exited before the display was ready')
            gl = subprocess.run(['glxinfo', '-B'], env=env, capture_output=True, text=True, timeout=5)
            if gl.returncode == 0:
                if 'OpenGL vendor string: NVIDIA Corporation' not in gl.stdout:
                    raise RuntimeError('The Android X display is not using the NVIDIA OpenGL driver')
                print(next(line for line in gl.stdout.splitlines() if line.startswith('OpenGL renderer string:')),
                      flush=True)
                break
            time.sleep(.5)
        else:
            raise RuntimeError('Timed out waiting for NVIDIA Xorg')
        app = subprocess.Popen([*unprivileged, env['APP_PATH'] + '/mixins/scripts/run.sh'],
                               env=env, cwd=env['HOME'])
        placed = False
        while not requested_stop:
            if xorg.poll() is not None:
                raise RuntimeError('The NVIDIA X display exited')
            if (status := app.poll()) is not None:
                return status
            if not placed:
                placed = place_emulator(env, screen_width, screen_height)
            time.sleep(.25)
        return 0
    finally:
        if requested_stop and app is not None and app.poll() is None:
            try:
                subprocess.run([*unprivileged, 'adb', 'emu', 'kill'], env=env,
                               capture_output=True, timeout=6)
            except subprocess.TimeoutExpired:
                pass
        stop(app, 17)
        stop(xorg, 5)


def main():
    avd = Path('/home/androidusr/emulator')
    with (avd / '.docker-android-nvidia-xorg.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        # A forced stop can leave an emulator PID from the previous container.
        for name in ('hardware-qemu.ini.lock', 'multiinstance.lock'):
            (avd / name).unlink(missing_ok=True)
        return run()


if __name__ == '__main__':
    raise SystemExit(main())
