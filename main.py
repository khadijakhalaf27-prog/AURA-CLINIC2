"""نقطة تشغيل مركز أورا:  python main.py   (أو: python main.py --selftest)"""
import logging
import os
import sys
import tempfile
from pathlib import Path

from PySide6.QtCore import QEventLoop, Qt, QThreadPool
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox

from app.config import APP_NAME, DATA_DIR, LOG_PATH
from app.context import AppContext
from app.ui.brand import SplashWindow
from app.ui.crash import install_crash_handler
from app.ui.dialogs import LoginDialog, RecoveryDialog
from app.ui.fonts import app_icon, load_brand_fonts, load_ui_fonts
from app.ui.main_window import MainWindow
from app.ui.style import LIGHT, build_palette, build_qss


def make_app(argv):
    app = QApplication(argv)
    app.setApplicationName(APP_NAME)
    app.setStyle("Fusion")
    app.setWindowIcon(app_icon())                       # شعار المركز لكل النوافذ والحوارات
    app.setLayoutDirection(Qt.RightToLeft)
    family = load_ui_fonts()                            # Tajawal مرفق: مظهر موحّد على كل الأجهزة
    font = QFont()
    font.setFamilies([family, "Cairo", "Segoe UI", "Tahoma", "Noto Sans Arabic"])
    font.setPointSize(11)
    app.setFont(font)
    app.setPalette(build_palette(LIGHT))
    app.setStyleSheet(build_qss(LIGHT))
    load_brand_fonts()
    return app


def drain_threads(app, timeout_ms=15000):
    """ينتظر انتهاء مهام الخلفية (نسخ احتياطي/SMS) ويسلّم نتائجها قبل الخروج، فلا تُتلَف الذاكرة عند الإغلاق."""
    QThreadPool.globalInstance().waitForDone(timeout_ms)
    app.processEvents()


def selftest() -> int:
    """فحص سريع للنسخة المجمّعة/CI: يبني النافذة ويمر على كل الصفحات ثم يخرج."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = make_app(sys.argv[:1])
    from app.ui.fonts import _families
    assert _families["latin"] == "Marcellus" and _families["arabic"] == "Amiri", "خطوط الهوية لم تُحمَّل"
    with tempfile.TemporaryDirectory() as d:
        ctx = AppContext.create(d)
        ctx.service.create_user("admin", "selftest-pass", "اختبار", "admin")
        ctx.user = ctx.service.authenticate("admin", "selftest-pass")
        window = MainWindow(ctx)
        for key in window.nav_buttons:
            window.navigate(key)
        ctx.backup.create()
        enc = Path(d) / "check.aurabak"                      # يتحقق أن مكتبة التشفير تعمل داخل النسخة المجمّعة أيضاً
        ctx.backup.export_encrypted(enc, "selftest-pass-123")
        ctx.backup.restore_file(enc, "selftest-pass-123")
        window.close()                                       # يوقف مؤقتات النافذة فلا تبدأ مهام خلفية جديدة
        drain_threads(app)                                   # ننتظر المهام الجارية قبل حذف المجلد المؤقت
    print("SELFTEST OK")
    return 0


def recover() -> int:
    """python main.py --reset-admin  ← استرجاع حساب المدير عند نسيان كلمة المرور."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(filename=LOG_PATH, level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    _app = make_app(sys.argv)                                # يجب إبقاء المرجع حياً
    ctx = AppContext.create(DATA_DIR)
    dlg = RecoveryDialog(ctx.service)
    if dlg.exec() == QDialog.Accepted:
        QMessageBox.information(None, APP_NAME, "تم الاسترجاع. شغّل البرنامج بشكل عادي وادخل بكلمة المرور الجديدة.")
    return 0


def main() -> int:
    code = _run()
    QThreadPool.globalInstance().waitForDone(10000)        # لا نخرج وفي الخلفية نسخة احتياطية قيد الكتابة
    return code


def _run() -> int:
    if "--selftest" in sys.argv:
        return selftest()
    if "--reset-admin" in sys.argv:
        return recover()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(filename=LOG_PATH, level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    install_crash_handler(LOG_PATH)
    app = make_app(sys.argv)
    splash = SplashWindow()                                  # شاشة الافتتاح أثناء تهيئة النظام
    splash.show()
    splash.set_progress(0.25, "جارٍ تهيئة قاعدة البيانات…")
    ctx = AppContext.create(DATA_DIR)
    splash.set_progress(0.6, "جارٍ تحميل الأقسام والخدمات…")
    ctx.service.stats()
    splash.set_progress(0.85, "جارٍ تجهيز الواجهة…")
    splash.wait_finished()
    app.setQuitOnLastWindowClosed(False)                     # لا نخرج بين إغلاق النافذة وعرض شاشة الدخول
    while True:
        login = LoginDialog(ctx.service)
        if login.exec() != QDialog.Accepted:                 # إلغاء/إغلاق شاشة الدخول = إنهاء البرنامج
            return 0
        ctx.user = login.user
        ctx.audit.actor = login.user["username"]
        window = MainWindow(ctx)
        loop, result = QEventLoop(), {}
        window.session_ended.connect(lambda out, r=result: (r.update(out=out), loop.quit()))
        window.show()
        loop.exec()
        ctx.user = ctx.audit.actor = None                    # تفريغ بيانات الجلسة قبل أي دخول جديد
        window.deleteLater()
        if not result.get("out"):                            # أُغلق البرنامج من زر النافذة
            return 0


if __name__ == "__main__":
    sys.exit(main())
