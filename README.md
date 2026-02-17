# Asset Editor

A cross-platform desktop application for editing and managing structured asset files, built with **PySide6** (Qt for Python). Developed by [NTUST CT-Lab](https://github.com/NTUST-CT-Lab).

## Features

- **Visual asset editing** — edit colors, images, strings, integers, prefixes, and other field types through a user-friendly GUI
- **Git integration** — clone, pull, and push asset repositories directly from the application
- **Resource management** — import/export images and data files with automatic path resolution
- **Internationalization (i18n)** — ships with English (`en_US`) and Traditional Chinese (`zh_TW`); easily extensible via `.po` files
- **Splash screen & guided setup** — first-run welcome wizard with language selection and repository configuration

## Screenshots

![1771335568429](documents/images/1771335568429.png)

![1771335984573](documents/images/1771335984573.png)

## Requirements

| Dependency |               Version                |
| :--------: | :----------------------------------: |
|   Python   |                 3.10+                |
|  PySide6   |                6.10.2                |
|    polib   |                 1.2.0                |
|     Git    | any recent version downloaded by you |

> **Note:** Git must be installed and available on your `PATH`. The application checks for Git at startup and will prompt you to install it if not found.

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/NTUST-CT-Lab/assets-editor.git
cd assets-editor
```

### 2. Install dependencies

```bash
pip install PySide6 polib
```

### 3. Run the application

```bash
python app.py
```

## Project Structure

```tree
assets-editor/
├── app.py                  # Application entry point
├── requirements.txt        # Python dependencies
├── LICENSE                 # BSD 3-Clause License
├── assets/                 # Static assets (icons, etc.)
├── documents/              # Documentation files
├── locales/                # Localization files (.po / .mo)
│   ├── en_US/
│   └── zh_TW/
├── scripts/
│   ├── export/             # Build & export scripts (Nuitka)
│   └── integration/        # CI / i18n helper scripts
└── sources/
    ├── __init__.py
    ├── asset_editor.py     # Main asset editor window
    ├── welcome.py          # Welcome / setup wizard
    ├── __editor_setup.py   # Editor initialization helpers
    ├── editor/             # Field-type editor widgets
    │   ├── interface/      # Abstract editor & array/mapping interfaces
    │   ├── management/     # Resource manager & path resolver
    │   ├── color.py        # Color picker editor
    │   ├── image.py        # Image picker editor
    │   ├── integer.py      # Integer spin-box editor
    │   ├── prefix.py       # Prefix editor
    │   └── string.py       # String line-edit editor
    ├── settings/            # App settings, Git helpers, l10n
    ├── splash/              # Splash screen
    └── utils/               # Shared utilities
```

## Building a Standalone Executable

You can package the application as a standalone directory (no Python installation required on the target machine) using [Nuitka](https://nuitka.net/). It has been tested on Windows 11.

### Prerequisites

- **Nuitka** — `pip install nuitka`
- **imageio (optional)** — `pip install imageio` (required for image handling for converting images to windows icon format during the build process)

### Build

```bash
nuitka --standalone \
       --output-dir=dist/windows \
       --plugin-enable=pyside6 \
       --windows-disable-console \
       --follow-imports \
       --remove-output \
       --show-progress \
       app.py
```

After the build finishes, copy the `locales/` and `assets/` directories into the output folder next to the generated executable.

A ready-made build configuration is available in `scripts/export/`.

## Localization

Translations are managed with GNU gettext `.po` files located under `locales/`. At startup the application automatically compiles `.po` files to `.mo` using [polib](https://github.com/izimobil/polib).

### Adding a new language

1. Create a directory: `locales/<locale>/LC_MESSAGES/`
2. Copy one of the existing `.po` files as a template
3. Translate the `msgstr` entries
4. Restart the application — `.mo` files are generated automatically

## License

This project is licensed under the **BSD 3-Clause License**. See [LICENSE](LICENSE) for details.

Copyright © 2025 碳技術實驗室 (NTUST CT-Lab)
