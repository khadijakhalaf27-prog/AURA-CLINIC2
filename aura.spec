# -*- mode: python ; coding: utf-8 -*-
# البناء:  pyinstaller aura.spec --noconfirm     (أو: python build.py)
a = Analysis(
    ["main.py"],
    pathex=["."],
    datas=[("assets/fonts", "assets/fonts"), ("assets/logo.png", "assets"), ("assets/ui", "assets/ui"), ("assets/departments", "assets/departments")],
    hiddenimports=[],
    # استبعاد وحدات كبيرة لا يستخدمها المشروع لتصغير الحجم
    excludes=["tkinter", "PySide6.QtQml", "PySide6.QtQuick", "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets",
              "PySide6.Qt3DCore", "PySide6.QtMultimedia", "PySide6.QtCharts", "PySide6.QtDataVisualization"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="AuraClinic",
          console=False, debug=False, strip=False, upx=False, icon="assets/logo.ico")
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="AuraClinic")
