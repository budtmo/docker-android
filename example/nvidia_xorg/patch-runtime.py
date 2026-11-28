"""Patch the pinned Docker-Android emulator launcher."""

from pathlib import Path
import sys


def replace_once(source, before, after):
    if source.count(before) != 1:
        raise RuntimeError('Unexpected Docker-Android launcher source')
    return source.replace(before, after, 1)


def patch(source):
    start = source.index('    def change_permission(self)')
    stop = source.index('    def _add_adb_key(self)', start)
    if "sudo chown 1300:1301" not in source[start:stop]:
        raise RuntimeError('Unexpected Docker-Android KVM setup')
    source = source[:start] + '''    def change_permission(self) -> None:
        if not os.access("/dev/kvm", os.R_OK | os.W_OK):
            raise RuntimeError("Pass /dev/kvm and its group to the emulator container")

''' + source[stop:]
    return replace_once(source, '''        if self.gpu == ENV.EMULATOR_GPU_HOST:
            basic_args += " -no-window"
            # Xvfb has no NVIDIA GLX: use the bundled ANGLE EGL with its Vulkan backend (NVIDIA)
            # instead of GLX/ANGLE-GL, which both fall back to Mesa llvmpipe
            env["ANDROID_EGL_ON_EGL"] = "1"
            env["ANGLE_DEFAULT_PLATFORM"] = "vulkan"
''', '''        if self.gpu == ENV.EMULATOR_GPU_HOST:
            # Gfxstream's desktop GLSL needs the native OpenGL contexts exposed by NVIDIA Xorg.
            env.pop("ANDROID_EGL_ON_EGL", None)
            env.pop("ANGLE_DEFAULT_PLATFORM", None)
''')


if __name__ == '__main__':
    launcher = Path(sys.argv[1])
    launcher.write_text(patch(launcher.read_text()))
    app = launcher.parent.parent / 'app.py'
    app.write_text(replace_once(app.read_text(),
                                '-display {display} -forever -shared {last_arg}',
                                '-display {display} -forever -shared -noshm -localhost {last_arg}'))
    supervisor = launcher.parents[3] / 'mixins/configs/process/supervisord-screen.conf'
    config = supervisor.read_text()
    start = config.index('[program:d_screen]')
    stop = config.index('[program:d_wm]', start)
    supervisor.write_text(config[:start] + config[stop:])
