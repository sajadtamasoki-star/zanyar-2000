
[app]
android.sdk_path = /usr/local/lib/android/sdk
p4a.branch = develop

title = ZANYAR 2000

package.name = zanyar2000

package.domain = org.zanyar

source.dir = .

source.include_exts = py,png,jpg,kv,atlas,ttf,mp3,wav

version = 0.1

requirements = python3,kivy

orientation = portrait

fullscreen = 1

android.api = 35

android.build_tools_version = 35.0.0
android.skip_update = False
android.minapi = 24

android.archs = arm64-v8a

android.accept_sdk_license = True

[buildozer]

log_level = 2

warn_on_root = 1
