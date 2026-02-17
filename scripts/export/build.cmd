@echo off

chcp 65001
set PYTHONUTF8=1
set PYTHONENCODING=utf-8

python  -m nuitka --python-flag=safe_path --jobs=-1 --lto=yes                                           ^
        --standalone                                                                                    ^
        --enable-plugin=pyside6                                                                         ^
        --windows-console-mode=disable                                                                  ^
        --include-data-file=./locales/=locales/=**/*.mo                                                 ^
        --include-data-dir=./assets/=assets/                                                            ^
        --file-description="Website Asset Editor"                                                       ^
        --file-version=1.1.1.5                                                                          ^
        --product-name="Asset Editor"                                                                   ^
        --product-version=1.1.1                                                                         ^
        --company-name="Carbon Technology Lab, National Taiwan University of Science and Technology"    ^
        --copyright="Copyleft (ɔ) 2026 Carbon Technology Lab. Licensed under BSD-3-Clause."             ^
        --windows-icon-from-ico=./assets/splash.png                                                     ^
        --report=app.build.log.xml --show-memory                                                        ^
        --output-dir=dist/windows --output-filename=ae.exe app.py
