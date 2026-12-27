#!/usr/bin/env bash
# استرجاع حساب المدير (لينكس/ماك): bash reset_admin.sh
cd "$(dirname "$0")" || exit 1
python3 main.py --reset-admin || { echo "فشلت النافذة الرسومية، سنستخدم الوضع النصي..."; python3 reset_admin_cli.py; }
