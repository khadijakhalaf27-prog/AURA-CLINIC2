"""استرجاع حساب المدير بالوضع النصي (بلا واجهة رسومية ولا PySide6):  python reset_admin_cli.py
يعمل بمكتبة بايثون القياسية فقط، فهو الحل الاحتياطي إن تعذّرت النافذة الرسومية."""
import getpass
import logging
import sys

from app.config import DB_PATH, LOG_PATH
from app.database import Database
from app.services import ClinicService, ValidationError


def ask_password() -> str:
    for _ in range(3):
        p1, p2 = getpass.getpass("كلمة المرور الجديدة (8 أحرف على الأقل): "), getpass.getpass("أعد كتابتها: ")
        if p1 == p2:
            return p1
        print("✗ كلمتا المرور غير متطابقتين، حاول مرة أخرى.")
    sys.exit("تم الإلغاء بعد 3 محاولات.")


def main() -> int:
    if not DB_PATH.exists():
        print(f"✗ لم أجد قاعدة البيانات في:\n  {DB_PATH}\n  شغّل البرنامج مرة واحدة على الأقل، أو اضبط AURA_DATA_DIR إن كنت تستخدم مجلداً آخر.")
        return 1
    svc = ClinicService(Database(DB_PATH))
    admins = [u for u in svc.list_users() if u["role"] == "admin"]
    try:
        if admins:
            print("حسابات المدير الموجودة:")
            for i, u in enumerate(admins, 1):
                print(f"  {i}) {u['username']} — {u['full_name']}")
            pick = input("رقم الحساب [1]: ").strip() or "1"
            if not pick.isdigit() or not 1 <= int(pick) <= len(admins):
                print("✗ اختيار غير صالح")
                return 1
            name = admins[int(pick) - 1]["username"]
            svc.reset_password(name, ask_password())
        else:
            print("لا يوجد أي حساب مدير، سيُنشأ حساب جديد.")
            name, full = input("اسم المستخدم (a-z 0-9): ").strip(), input("الاسم الكامل: ").strip()
            svc.create_user(name, ask_password(), full, "admin")
    except ValidationError as e:
        print(f"✗ {e}")
        return 1
    logging.basicConfig(filename=LOG_PATH, level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    logging.getLogger("aura").warning("تم استرجاع حساب المدير (وضع نصي): %s", name)
    print(f"✓ تم. ادخل الآن إلى البرنامج بالحساب «{name}» وكلمة المرور الجديدة.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
