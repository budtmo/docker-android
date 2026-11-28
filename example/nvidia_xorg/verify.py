"""Check Android GPU rendering, guest screenshots, and the noVNC display."""

import argparse
import asyncio
import base64
import io
import json
from pathlib import Path
import subprocess
import time

from PIL import Image, ImageChops
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent


def adb(container, *args):
    return subprocess.check_output(['docker', 'exec', '--user', '1300:1301', '--env', 'HOME=/home/androidusr',
                                    container, 'adb', *args], timeout=15)


def verify_guest(container):
    deadline = time.monotonic() + 180
    while True:
        try:
            if adb(container, 'shell', 'getprop', 'sys.boot_completed').strip() == b'1':
                break
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            pass
        if time.monotonic() >= deadline:
            raise RuntimeError('Android did not finish booting')
        time.sleep(2)
    info = json.loads(adb(container, 'shell', 'cmd', 'gpu', 'vkjson'))
    devices = [device['properties']['deviceName'] for device in info['devices']]
    if not any('NVIDIA' in device for device in devices):
        raise RuntimeError(f'Android is using Vulkan devices {devices}')
    surfaceflinger = adb(container, 'shell', 'dumpsys', 'SurfaceFlinger').decode()
    renderer = next((line for line in surfaceflinger.splitlines() if line.startswith('GLES:')), '')
    if 'NVIDIA' not in renderer:
        raise RuntimeError(f'Android is not rendering OpenGL ES on NVIDIA: {renderer}')
    adb(container, 'shell', 'input', 'keyevent', 'KEYCODE_WAKEUP')
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        with Image.open(io.BytesIO(adb(container, 'exec-out', 'screencap', '-p'))) as image:
            if any(minimum != maximum for minimum, maximum in image.convert('RGB').getextrema()):
                return devices, renderer
        time.sleep(1)
    raise RuntimeError('Android captures remained a solid color after waking the screen')


async def verify_web(container, port):
    async def frame(canvas):
        url = await canvas.evaluate('canvas => canvas.toDataURL()')
        with Image.open(io.BytesIO(base64.b64decode(url.partition(',')[2]))) as image:
            return image.convert('RGB')

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(channel='chrome')
        try:
            page = await browser.new_page()
            await page.goto(f'http://127.0.0.1:{port}/vnc.html?autoconnect=1&resize=scale')
            canvas = page.locator('#noVNC_container canvas')
            await canvas.wait_for(state='visible', timeout=20000)
            await page.wait_for_function("document.documentElement.classList.contains('noVNC_connected')")
            await asyncio.to_thread(adb, container, 'shell', 'input', 'keyevent', 'KEYCODE_HOME')
            await page.wait_for_timeout(1200)
            initial = await frame(canvas)
            await asyncio.to_thread(adb, container, 'shell', 'am', 'start', '-W', '-a', 'android.settings.SETTINGS')
            async with asyncio.timeout(15):
                while True:
                    updated = await frame(canvas)
                    if initial.size == updated.size:
                        difference = ImageChops.difference(initial, updated).convert('L')
                        if sum(difference.histogram()[15:]) > initial.width * initial.height * .02:
                            break
                    await asyncio.sleep(.25)
        finally:
            await browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=6080)
    parser.add_argument('--container')
    args = parser.parse_args()
    container = args.container or subprocess.check_output(
        ['docker', 'compose', '-p', 'docker-android-nvidia-xorg', '-f', str(ROOT / 'compose.yaml'), 'ps', '-q', 'android'],
        text=True,
    ).strip()
    if not container:
        parser.error('The Android container is not running')
    devices, renderer = verify_guest(container)
    asyncio.run(verify_web(container, args.port))
    print(renderer)
    print(f'Verified Vulkan on {", ".join(devices)}, a non-black Android screenshot, and Web display updates')


if __name__ == '__main__':
    main()
