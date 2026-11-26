# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller Specification File for SortLab.
Packages the PySide6 desktop application, custom Qt painter widgets,
PyQtGraph charts, ReportLab vector graphics, and SQLite persistence into a standalone Windows EXE.
"""
import os
import sys

block_cipher = None

project_dir = os.path.abspath(os.curdir)

datas = [
    (os.path.join(project_dir, 'sortlab', 'assets'), os.path.join('sortlab', 'assets')),
]

hiddenimports = [
    'PySide6.QtCore',
    'PySide6.QtGui',
    'PySide6.QtWidgets',
    'pyqtgraph',
    'pyqtgraph.graphicsItems',
    'reportlab',
    'reportlab.lib',
    'reportlab.lib.colors',
    'reportlab.lib.pagesizes',
    'reportlab.lib.styles',
    'reportlab.platypus',
    'reportlab.graphics',
    'reportlab.graphics.shapes',
    'reportlab.graphics.charts.barcharts',
    'sqlite3',
    'numpy',
    'scipy',
]

a = Analysis(
    ['main.py'],
    pathex=[project_dir],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'unittest'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='SortLab',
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
    icon=os.path.join(project_dir, 'sortlab', 'assets', 'sortlab.ico'),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='SortLab',
)
