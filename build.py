"""بناء نسخة تنفيذية قابلة للتوزيع:  python build.py
الناتج: dist/AuraClinic/  (انسخ المجلد كاملاً؛ على ويندوز شغّل AuraClinic.exe)
يُجرى فحص ذاتي للنسخة المبنية بعد البناء للتأكد أنها تعمل.
"""
import os
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(cmd, **kw):
    print("›", " ".join(map(str, cmd)))
    subprocess.run(cmd, check=True, cwd=ROOT, **kw)


def main():
    run([sys.executable, "-m", "pip", "install", "-q", "pyinstaller", "-r", "requirements.txt"])
    run([sys.executable, "-m", "PyInstaller", "aura.spec", "--noconfirm", "--clean"])
    exe = ROOT / "dist" / "AuraClinic" / ("AuraClinic.exe" if platform.system() == "Windows" else "AuraClinic")
    env = {**os.environ, "QT_QPA_PLATFORM": "offscreen"}
    run([exe, "--selftest"], env=env)
    import shutil
    shutil.copy(ROOT / "reset_admin.bat", exe.parent / "reset_admin.bat")   # استرجاع المدير بنقرتين
    print(f"\n✔ تم البناء: {exe.parent}")


if __name__ == "__main__":
    main()
