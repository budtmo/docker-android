
<p align="center">
  <img id="header" src="./images/logo_docker-android.png" />
</p>

[![Paypal Donate](https://img.shields.io/badge/paypal-donate-blue.svg)](http://paypal.me/budtmo) [![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com) [![codecov](https://codecov.io/gh/budtmo/docker-android/branch/master/graph/badge.svg)](https://codecov.io/gh/budtmo/docker-android) [![Join the chat at https://gitter.im/budtmo/docker-android](https://badges.gitter.im/budtmo/docker-android.svg)](https://gitter.im/budtmo/docker-android?utm_source=badge&utm_medium=badge&utm_campaign=pr-badge&utm_content=badge) [![GitHub release](https://img.shields.io/github/release/budtmo/docker-android.svg)](https://github.com/budtmo/docker-android/releases)

Docker-Android is a docker image built to be used for everything related to Android. It can be used for Application development and testing (native, web and hybrid-app).

Gold Sponsors
-------------

<p align="center">
  <a href="https://www.webshare.io/?referral_code=0f7q99htymgf">
    <img src="./images/sponsor_webshare.png" alt="WebShare" width="500">
  </a>
</p>

[Webshare](https://www.webshare.io/?referral_code=0f7q99htymgf) **offers premium residential, ISP, and datacenter proxies at the lowest prices**, with HTTP(S) and SOCKS5 support. 80M+ IPs in 195 countries, a 99.97% success rate, and 10 free proxies to start (no card required). **Get 20% off your first purchase with code BUDTMO20**. Try this now!.

<p align="center">
  <a href="https://proxy-seller.com/?utm_source=github&utm_medium=referral&utm_campaign=budtmo&utm_term=github">
    <img src="./images/sponsor_proxyseller.png" alt="ProxySeller" width="500">
  </a>
</p>

[Proxy-Seller](https://proxy-seller.com/?utm_source=github&utm_medium=referral&utm_campaign=budtmo&utm_term=github) gives you reliable proxy infrastructure for any workflow: private residential, mobile (4G/5G/LTE), ISP, and datacenter IPv4/IPv6 proxies, all with HTTP(S) and SOCKS5 support. Tap into 47M+ residential IPs across 220+ locations, target exactly the country, city, or ISP you need, and count on 99.7% uptime backed by 24/7 support. Get 15% off with promo code **BUDTMO**.

Advantages of using this project
--------------------------------
1. Emulator with different device profile and skins, such as Samsung Galaxy S6, LG Nexus 4, HTC Nexus One and more.
2. Support vnc to be able to see what happen inside docker container
3. Support log sharing feature where all logs can be accessed from web-UI
4. Ability to control emulator from outside container by using adb connect
5. Integrated with other cloud solutions, e.g. [Genymotion Cloud](https://www.genymotion.com/cloud/)
6. It can be used to build Android project
7. It can be used to run unit and UI-Test with different test-frameworks, e.g. Appium, Espresso, etc.
8. It support (http) docker-android MCP-Server (beta-version)
9. It support Appium MCP
10. It support AI-Agent (beta-version) - supported local-LLM server: Ollama, VLLM

<p align="center">
  <img src="./images/mcp_and_ai_agent.png">
</p>

<p align="center">
  <img src="./images/mcp_appium_and_ai_agent.png">
</p>

List of Docker-Images
---------------------
|Android   |API   |Usage Type   |Image with latest release version   |Image with specific release version|
|:---|:---|:---|:---|:---|
|11.0|30|Development |budtmo/docker-android:emulator_11.0|budtmo/docker-android:emulator_11.0_<release_version>|
|12.0|32|Development |budtmo/docker-android:emulator_12.0|budtmo/docker-android:emulator_12.0_<release_version>|
|13.0|33|Development |budtmo/docker-android:emulator_13.0|budtmo/docker-android:emulator_13.0_<release_version>|
|14.0|34|Development |budtmo/docker-android:emulator_14.0|budtmo/docker-android:emulator_14.0_<release_version>|
|11.0|30|Production-like |budtmo/docker-android:emulator_playstore_11.0|budtmo/docker-android:emulator_playstore_11.0_<release_version>|
|12.0|32|Production-like |budtmo/docker-android:emulator_playstore_12.0|budtmo/docker-android:emulator_playstore_12.0_<release_version>|
|13.0|33|Production-like |budtmo/docker-android:emulator_playstore_13.0|budtmo/docker-android:emulator_playstore_13.0_<release_version>|
|14.0|34|Production-like |budtmo/docker-android:emulator_playstore_14.0|budtmo/docker-android:emulator_playstore_14.0_<release_version>|
|-|-|-|budtmo/docker-android:genymotion|budtmo/docker-android:genymotion_<release_version>|
|-|-|-|budtmo/docker-android:mcp|budtmo/docker-android:mcp_<release_version>|

List of Devices
---------------

Type   | Device Name
-----  | -----
Phone  | Samsung Galaxy S10
Phone  | Samsung Galaxy S9
Phone  | Samsung Galaxy S8
Phone  | Samsung Galaxy S7 Edge
Phone  | Samsung Galaxy S7
Phone  | Samsung Galaxy S6
Phone  | Nexus 4
Phone  | Nexus 5
Phone  | Nexus One
Phone  | Nexus S
Tablet | Nexus 7
Tablet | Pixel C

Requirements
------------

1. Docker is installed on your system.

Quick Start
-----------

1. If you use ***Ubuntu OS*** on your host machine, you can skip this step. For ***OSX*** and ***Windows OS*** user, you need to use Virtual Machine that support Virtualization with Ubuntu OS because the image can be run under ***Ubuntu OS only***.

2. Your machine should support virtualization. To check if the virtualization is enabled is:
    ```
    sudo apt install cpu-checker
    kvm-ok
    ```

3. Run Docker-Android container
    ```
    docker run -d -p 6080:6080 -e EMULATOR_DEVICE="Samsung Galaxy S10" -e WEB_VNC=true --device /dev/kvm --name android-container budtmo/docker-android:emulator_14.0
    ```

4. Open ***http://localhost:6080*** to see inside running container.

5. To check the status of the emulator
    ```
    docker exec -it android-container cat device_status
    ```

Using Nvidia GPU
----------------

1. Make sure you have already installed and configured all needed nvidia components, e.g. nvidia-smi

2. Run Docker-Android container
    ```
    docker run -d -p 6080:6080 -e EMULATOR_DEVICE="Samsung Galaxy S10" -e WEB_VNC=true -e EMULATOR_GPU=host -e NVIDIA_DRIVER_CAPABILITIES=all --device /dev/kvm --gpus all --name android-container budtmo/docker-android:emulator_14.0
    ```

3. Make sure that Nvidia GPU is used
    ```
    docker exec -it android-container adb shell dumpsys SurfaceFlinger | grep -i GLES
    ```

**Note:** With `EMULATOR_GPU=host` on NVIDIA, the emulator renders on the GPU and runs headless, but its screen is black. Android works normally, so ADB, Appium and tests are unaffected. However, Some of Android's screen-composition shaders fail to compile on that path, so every captured frame is black. This affects noVNC, scrcpy, `screencap`, `screenrecord` and Appium screenshots.

Using AMD or Intel GPU
----------------------

1. Make sure the host has a working Mesa driver (`amdgpu`/`i915`) and a render node, e.g. `ls -l /dev/dri/renderD128`

2. Run Docker-Android container, passing the render node and its group so that the emulator user can open it
    ```
    docker run -d -e EMULATOR_DEVICE="Samsung Galaxy S10" -e EMULATOR_GPU=host --device /dev/kvm --device /dev/dri/renderD128 --group-add $(stat -c %g /dev/dri/renderD128) --name android-container budtmo/docker-android:emulator_14.0
    ```

3. Make sure that the GPU is used
    ```
    docker exec -it android-container grep "Selecting Vulkan device" /home/androidusr/logs/device.stdout.log
    ```

The emulator runs headless (`-no-window`), so noVNC does not show it, but ADB, Appium and `screencap` screenshots work. Tested with an AMD Radeon RX 5700 XT (RADV NAVI10) and the integrated GPU of a Ryzen 7 5700G (RADV RENOIR).

Persisting data
-----------

The default behaviour is to destroy the emulated device on container restart. To persist data, you need to mount a volume at `/home/androidusr`:
    ```
    docker run -v data:/home/androidusr budtmo/docker-android:emulator_14.0
    ```

WSL2 Hardware acceleration (Windows 11 only)
-----------

Credit goes to [Guillaume - The Parallel Interface blog](https://www.paralint.com/2022/11/find-new-modified-and-unversioned-subversion-files-on-windows)

[Microsoft - Advanced settings configuration in WSL](https://learn.microsoft.com/en-us/windows/wsl/wsl-config)


1. Add yourself to the `kvm` usergroup.
    ```
    sudo usermod -a -G kvm ${USER}
    ```

2. Add necessary flags to `/etc/wsl.conf` to their respective sections.
    ```
    [boot]
    command = /bin/bash -c 'chown -v root:kvm /dev/kvm && chmod 660 /dev/kvm'
    ```

    Then, using PowerShell, open a notepad on `notepad $env:USERPROFILE\.wslconfig`. Inside, put these other flags:
    ```
    [wsl2]
    nestedVirtualization=true
    ```

4. Restart WSL2 via CMD prompt or Powershell
    ```
    wsl --shutdown
    ```


`command = /bin/bash -c 'chown -v root:kvm /dev/kvm && chmod 660 /dev/kvm'` sets `/dev/kvm` to `kvm` usergroup rather than the default `root` usergroup on WSL2 startup.

`nestedVirtualization` flag is only available to Windows 11.

If this setup does not work, you may have an old WSL version. In that case, ignore `\.wslconfig` and put everything on `/etc/wsl.conf`, including the `[wsl2]` flag.

Talk to Your Emulator: AI-Agent & MCP
-------------------------------------

Control the emulator in plain language, e.g. *"open the Settings app"*, powered by your own local LLM (Ollama or vLLM). Ready-to-run examples:

1. [Docker-Android MCP + AI-Agent](./example/docker_android_mcp_and_ai_agent/docker-compose.yml)
2. [Appium MCP + AI-Agent](./example/appium_mcp_and_ai_agent/docker-compose.yml)

Use-Cases
---------

1. [Build Android project](./documentations/USE_CASE_BUILD_ANDROID_PROJECT.md)
2. [UI-Test with Appium](./documentations/USE_CASE_APPIUM.md)
3. [Control Android emulator on host machine](./documentations/USE_CASE_CONTROL_EMULATOR.md)
4. [SMS Simulation](./documentations/USE_CASE_SMS.md)
5. [Jenkins](./documentations/USE_CASE_JENKINS.md)
6. [Deploying on cloud (Azure, AWS, GCP)](./documentations/USE_CASE_CLOUD.md)

Custom-Configurations
---------------------

This [document](./documentations/CUSTOM_CONFIGURATIONS.md) contains information about configurations that can be used to enable some features, e.g. log-sharing, etc.

Genymotion
----------

<p align="center">
  <img id="geny" src="./images/logo_genymotion_and_dockerandroid.png" width="300"/>
</p>

For you who do not have ressources to maintain the simulator or to buy machines or need different device profiles, you can give a try by using [Genymotion SAAS](https://cloud.geny.io/). Docker-Android is [integrated with Genymotion](https://www.genymotion.com/blog/partner_tag/docker/) on different cloud services, e.g. Genymotion SAAS, AWS, GCP, Alibaba Cloud. Please follow [this document](./documentations/THIRD_PARTY_GENYMOTION.md) for more detail.

Emulator Skins
--------------
The Emulator skins are taken from [Android Studio IDE](https://developer.android.com/studio) and [Samsung Developer Website](https://developer.samsung.com/)

USERS
-----

<a href="https://lookerstudio.google.com/s/iGaemHJqQvg">
  <p align="center">
    <img src="./images/docker-android_users.png" alt="docker-android-users" width="800" height="600">
  </p>
</a>

PRO VERSION
-----------

Due to high requests for help and to be able to actively maintain the projects, the creator has decided to create docker-android-pro. Docker-Android-Pro is a sponsor based project which mean that the docker image of pro-version can be pulled only by [active sponsor](https://github.com/sponsors/budtmo).

The differences between normal version and pro version are:

|Feature   |Normal   |Pro   |Comment|
|:---|:---|:---|:---|
|user-behavior-analytics|Yes|No|-|
|AI-Agent|No|Yes|Currently supported local-LLM server: Ollama, VLLM, It can also control emulator via REST-API|
|proxy|No|Yes|Set up company proxy on Android emulator on fly|
|language|No|Yes|Set up language on Android emulator on fly|
|Older Android version|No|Yes|Support other newer Android version e.g. Android 9 and Android 10|
|Newer Android version|No|Yes|Support other newer Android version e.g. Android 15, Android 16, Android 17, etc|
|root-privileged|No|Yes|Able to run command with security privileged|
|Selenium 4.x integration|No|Yes|Running Appium UI-Tests againt one (Selenium Hub) endpoint for Android- and iOS emulator(s) / device(s)|
|multiple Android-Simulators|No|Yes (soon)|Save resources by having multiple Android-Simulators on one docker-container|
|Google Play Store|No|Yes (soon)|-|
|Video Recording|No|Yes (soon)|Helpful for debugging|

List pro-version images:

|Android   |API   |Usage Type   |Image with latest release version   |Image with specific release version|
|:---|:---|:---|:---|:---|
|9.0|28|Development |budtmo2/docker-android-pro:emulator_9.0|budtmo2/docker-android-pro:emulator_9.0_<release_version>|
|10.0|29|Development |budtmo2/docker-android-pro:emulator_10.0|budtmo2/docker-android-pro:emulator_10.0_<release_version>|
|11.0|30|Development |budtmo2/docker-android-pro:emulator_11.0|budtmo2/docker-android-pro:emulator_11.0_<release_version>|
|12.0|32|Development |budtmo2/docker-android-pro:emulator_12.0|budtmo2/docker-android-pro:emulator_12.0_<release_version>|
|13.0|33|Development |budtmo2/docker-android-pro:emulator_13.0|budtmo2/docker-android-pro:emulator_13.0_<release_version>|
|14.0|34|Development |budtmo2/docker-android-pro:emulator_14.0|budtmo2/docker-android-pro:emulator_14.0_<release_version>|
|15.0|35|Development |budtmo2/docker-android-pro:emulator_15.0|budtmo2/docker-android-pro:emulator_15.0_<release_version>|
|16.0|36|Development |budtmo2/docker-android-pro:emulator_16.0|budtmo2/docker-android-pro:emulator_16.0_<release_version>|
|17.0|37|Development |budtmo2/docker-android-pro:emulator_17.0|budtmo2/docker-android-pro:emulator_17.0_<release_version>|
|9.0|28|Production-like |budtmo2/docker-android-pro:emulator_playstore_9.0|budtmo2/docker-android-pro:emulator_playstore_9.0_<release_version>|
|10.0|29|Production-like |budtmo2/docker-android-pro:emulator_playstore_10.0|budtmo2/docker-android-pro:emulator_playstore_10.0_<release_version>|
|11.0|30|Production-like |budtmo2/docker-android-pro:emulator_playstore_11.0|budtmo2/docker-android-pro:emulator_playstore_11.0_<release_version>|
|12.0|32|Production-like |budtmo2/docker-android-pro:emulator_playstore_12.0|budtmo2/docker-android-pro:emulator_playstore_12.0_<release_version>|
|13.0|33|Production-like |budtmo2/docker-android-pro:emulator_playstore_13.0|budtmo2/docker-android-pro:emulator_playstore_13.0_<release_version>|
|14.0|34|Production-like |budtmo2/docker-android-pro:emulator_playstore_14.0|budtmo2/docker-android-pro:emulator_playstore_14.0_<release_version>|
|15.0|35|Production-like |budtmo2/docker-android-pro:emulator_playstore_15.0|budtmo2/docker-android-pro:emulator_playstore_15.0_<release_version>|
|16.0|36|Production-like |budtmo2/docker-android-pro:emulator_playstore_16.0|budtmo2/docker-android-pro:emulator_playstore_16.0_<release_version>|
|17.0|37|Production-like |budtmo2/docker-android-pro:emulator_playstore_17.0|budtmo2/docker-android-pro:emulator_playstore_17.0_<release_version>|
|-|-|-|budtmo2/docker-android-pro:agent|budtmo2/docker-android-pro:agent_<release_version>|
|-|-|-|budtmo2/docker-android-pro:selenium|budtmo2/docker-android-pro:selenium_<release_version>|

This [document](./documentations/DOCKER-ANDROID-PRO.md) contains detail information about how to use docker-android-pro.

Bronze Sponsors
---------------

<p align="center">
  <a href="https://byteful.com/?utm_source=github&utm_medium=github-sponsor&utm_campaign=docker_android_github_sponsorship">
    <img src="./images/sponsor_byteful.png" alt="Byteful" width="400">
  </a>
</p>

[Byteful](https://byteful.com/?utm_source=github&utm_medium=github-sponsor&utm_campaign=docker_android_github_sponsorship) supplies ethical residential, mobile, ISP, and datacenter proxies, plus scraping and AI automation tools. **Use code DOCKERANDROID10: 10% off residential proxies.**

LICENSE
-------
See [License](LICENSE.md)
