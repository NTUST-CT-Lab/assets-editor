from typing import (Iterable, Mapping, )
import random
import pathlib
import gettext
import os

from PySide6.QtCore import QLocale, QStandardPaths, QSettings


__version__ = "1.1.0.0"

from .git import *

def get_settings():
    s = QSettings(QSettings.Scope.UserScope, "NTUST-CT-Lab", "Asset Editor")
    return s

def get_setting(group: str, key: str, default: T = None) -> T | Any:
    s = get_settings()
    s.beginGroup(group)
    value = s.value(key, default)
    s.endGroup()
    return value

def set_setting(group: str, key: str, value: Any):
    s = get_settings()
    s.beginGroup(group)
    s.setValue(key, value)
    s.endGroup()

def get_available_localizations() -> Iterable[Any]:
    v = get_setting(
        "l10n", "available_locales",
        [l for l in os.listdir(get_localization_path()) if os.path.isdir(os.path.join(get_localization_path(), l))]
    )
    if not isinstance(v, Iterable):
        v = [v]
    return v

def get_localization_names() -> Mapping[str, str]:
    names = {}
    for loc in get_available_localizations():
        locale = QLocale(loc)
        names[loc] = locale.nativeLanguageName()
    return names

def get_localization() -> str: # return the first available locale or system locale if no available locale is set
    return get_setting("l10n", "locale", next(iter(get_available_localizations()), QLocale.system().name()))

def set_localization(locale: str):
    s = get_settings()
    s.beginGroup("l10n")
    s.setValue("locale", locale)
    s.endGroup()

def get_localization_path() -> str:
    return "locales"

def load_localization(domain: str):
    locale = get_localization()
    if locale:
        return gettext.translation(domain, localedir=get_localization_path(), languages=[locale], fallback=True)
    else:
        return gettext.NullTranslations()
    
def get_icon_path():
    return "assets/splash.png"

def get_repository_url():
    return "https://github.com/NTUST-CT-Lab/assets"

def get_temporary_path():
    return pathlib.Path(
        QStandardPaths.writableLocation(QStandardPaths.StandardLocation.TempLocation)
    ) / ''.join(random.choices("abcdefghijklmnopqrstuvwxyz0123456789", k=16))

if __name__ == "__main__":
    print(get_available_localizations())
    print(get_localization())
    pass
