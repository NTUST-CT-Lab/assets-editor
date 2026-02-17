#!/bin/sh
# Windows and Linux can run this script to update the submodules 2> nul
# to the latest commit on the master branch.                     2> nul

set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
export PYTHONUTF8=1
export PYTHONIOENCODING=utf-8

python -m Tools.i18n.pygettext -d app -p locales app.py
python -m Tools.i18n.pygettext -d welcome -p locales src/welcome.py
python -m Tools.i18n.pygettext -d editor -p locales src/asset_editor.py
python -m Tools.i18n.pygettext -d assets -p locales src/__editor_setup.py
