"""Run Docker-Android with the selected host NVIDIA GPU and local noVNC."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
LIBRARY_DIR = '/opt/android-nvidia'
DRIVER_LIBRARIES = ('libcuda.so', 'libnvidia-', 'libGLX_nvidia.so', 'libEGL_nvidia.so',
                    'libGLESv1_CM_nvidia.so', 'libGLESv2_nvidia.so')
NVIDIA_XORG_MODULES = Path('/usr/lib/x86_64-linux-gnu/nvidia/xorg')
COMPOSE = ['docker', 'compose', '--project-name', 'docker-android-nvidia-xorg', '-f', str(ROOT / 'compose.yaml')]


def output(*command):
    return subprocess.check_output(command, text=True).strip()


def override(index):
    address = output('nvidia-smi', '-i', index, '--query-gpu=pci.bus_id', '--format=csv,noheader')
    # nvidia-smi reports an eight-digit PCI domain, while sysfs uses four.
    bus_id = address[-12:].lower()
    info = Path(f'/proc/driver/nvidia/gpus/{bus_id}/information').read_text()
    minor = re.search(r'^Device Minor:\s*(\d+)', info, re.MULTILINE)
    if not minor:
        raise ValueError('NVIDIA device minor number is unavailable')
    drm = [str(Path('/dev/dri') / node.name) for node in Path('/sys/class/drm').iterdir()
           if re.fullmatch(r'(card|renderD)\d+', node.name) and (node / 'device').resolve().name == bus_id]
    if len(drm) != 2:
        raise ValueError(f'Expected NVIDIA card and render nodes for {bus_id}')
    devices = [f'/dev/nvidia{minor[1]}', '/dev/nvidiactl', '/dev/nvidia-uvm',
               '/dev/nvidia-modeset', *drm]
    groups = sorted({str(gid) for path in ['/dev/kvm', *devices] if (gid := Path(path).stat().st_gid)})
    libraries = {}
    for row in output('ldconfig', '-p').splitlines():
        match = re.match(r'\s+(\S+) \([^)]*x86-64[^)]*\) => (\S+)$', row)
        if match:
            name, path = match.groups()
            if name.startswith(DRIVER_LIBRARIES):
                libraries.setdefault(name, str(Path(path).resolve(strict=True)))
    if 'libGLX_nvidia.so.0' not in libraries:
        raise ValueError('The 64-bit NVIDIA driver libraries were not found')
    for module in ('nvidia_drv.so', 'libglxserver_nvidia.so'):
        if not (NVIDIA_XORG_MODULES / module).is_file():
            raise ValueError(f'NVIDIA Xorg module is missing: {module}')
    libraries['nvidia_icd.json'] = '/usr/share/vulkan/icd.d/nvidia_icd.json'
    for path in libraries.values():
        if not Path(path).is_file():
            raise ValueError(f'NVIDIA driver file is missing: {path}')

    _, bus, slot, function = re.split(r'[:.]', bus_id)
    volumes = [{'type': 'bind', 'source': path, 'target': f'{LIBRARY_DIR}/{name}', 'read_only': True}
               for name, path in sorted(libraries.items())]
    volumes.append({'type': 'bind', 'source': str(NVIDIA_XORG_MODULES), 'target': f'{LIBRARY_DIR}/xorg',
                    'read_only': True})
    return {'services': {'android': {
        'devices': [f'{path}:{path}' for path in devices],
        'group_add': groups,
        'environment': {
            'LD_LIBRARY_PATH': LIBRARY_DIR,
            'VK_DRIVER_FILES': f'{LIBRARY_DIR}/nvidia_icd.json',
            'ANDROID_NVIDIA_BUS_ID': 'PCI:' + ':'.join(str(int(part, 16)) for part in (bus, slot, function)),
            'ANDROID_NVIDIA_GROUPS': ','.join(groups),
        },
        'volumes': volumes,
    }}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gpu', default='0', help='NVIDIA device index or UUID (default: 0)')
    parser.add_argument('--no-build', action='store_true', help='Use the existing local image for up')
    parser.add_argument('command', choices=['up', 'config', 'stop', 'down', 'logs', 'ps'])
    args = parser.parse_args()
    if args.command not in ('up', 'config'):
        return subprocess.call([*COMPOSE, args.command])
    try:
        data = override(args.gpu)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f'Unable to configure the Android GPU: {exc}\n')
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json') as file:
        json.dump(data, file)
        file.flush()
        flags = ['--detach', '--no-build' if args.no_build else '--build'] if args.command == 'up' else []
        return subprocess.call([*COMPOSE, '-f', file.name, args.command, *flags])


if __name__ == '__main__':
    raise SystemExit(main())
