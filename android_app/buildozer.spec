[app]
title = Qureo Auto Solver 2026
package.name = qureosolver2026
package.domain = org.qureo.solver
source.dir = protected
source.include_exts = py,json,so
source.exclude_dirs = __pycache__,.git,.venv,venv
version = 1.0.1
requirements = python3,kivy==2.3.0,requests,urllib3,certifi,charset-normalizer,idna,pyTelegramBotAPI
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,ACCESS_NETWORK_STATE
android.api = 33
android.minapi = 21
android.archs = arm64-v8a,armeabi-v7a
android.allow_backup = False

[buildozer]
log_level = 2
warn_on_root = 1
