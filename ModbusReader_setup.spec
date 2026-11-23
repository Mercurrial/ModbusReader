# -*- mode: python ; coding: utf-8 -*-
# One-FOLDER build for the installer (installer/ModbusReader.iss):
# dist/ModbusReader/ModbusReader.exe + _internal/. Starts at once — nothing to
# unpack, so no splash — and the installer copies the folder as it is.
# Build both with: python tools/build_installer.py
import os
import sys
from PyInstaller.utils.hooks import collect_submodules

sys.path.insert(0, os.path.abspath(SPECPATH))
from tools.version_resource import version_info  # Explorer → Properties → Details

hiddenimports = ['openpyxl', 'PyQt6.QtSvg']
hiddenimports += collect_submodules('pyqtgraph')


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[('assets/app.png', 'assets'), ('assets/app.ico', 'assets'),
           ('LICENSE', '.'), ('THIRD_PARTY_LICENSES.md', '.'),   # GPL: the licence travels with the program
           ('examples/demo.mbproj', 'examples'),                # «Демо-проект» on the empty map
           ('examples/demo_en.mbproj', 'examples')],            # …and its English twin
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['pyi_splash'],  # The installed app uses its Qt splash.
    noarchive=False,
    optimize=0,
)
# Never used: the app draws with QPainter (pyqtgraph useOpenGL=False), so
# Qt's software OpenGL (20 MB) and its PDF engine only made the download and
# every install heavier.
_UNUSED = ('opengl32sw.dll', 'qt6pdf.dll', 'qpdf.dll')
# Qt links to the Windows ICU APIs. A top-level copy discovered on PATH
# can export a different ABI and shadow the system DLL at startup.
_SYSTEM_ICU = {'icu.dll', 'icuin.dll', 'icuuc.dll'}
a.binaries = [b for b in a.binaries
              if not any(u in b[0].lower() for u in _UNUSED)
              and b[0].lower() not in _SYSTEM_ICU
              and not b[0].lower().startswith('icudt')]
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='ModbusReader',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/app.ico',
    version=version_info('ModbusReader.exe'),
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='ModbusReader',
)
