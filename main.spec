# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path


SPEC_PATH = Path(SPEC).resolve()
PROJECT_ROOT = SPEC_PATH.parent
ICON_PATH = PROJECT_ROOT / "assets/images/icon.ico"

# PySide6 modules are found by PyInstaller's built-in hooks from the imports
# in src/. The writable config/ folder is created by the app on first run.
added_files = [
    ("assets", "assets"),
    ("README.md", "."),
    ("LICENSE", "."),
    ("VERSION", "."),
]

a = Analysis(
    ["src/main.py"],
    pathex=[str(PROJECT_ROOT), str(PROJECT_ROOT / "src")],
    binaries=[],
    datas=added_files,
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter", "pygame"],
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="IdleMon",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,  # UPX can corrupt Qt DLLs.
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # Keep assets/ beside IdleMon.exe, where paths.get_base_path() looks,
    # instead of PyInstaller 6's default _internal/ folder.
    contents_directory=".",
    icon=str(ICON_PATH) if ICON_PATH.exists() else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    name="IdleMon",
)
