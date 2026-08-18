@echo off
echo ============================================================
echo RESETTING RESUMEBELL & MEDIATION SERVER MYSQL DATABASES
echo ============================================================

set SCRIPT_DIR=%~dp0

powershell -Command "Set-Content -Path '%SCRIPT_DIR%ResumeBell-PHP\storage\records.json' -Value '[]' -Encoding UTF8"
powershell -Command "Set-Content -Path '%SCRIPT_DIR%ResumeBell-PHP\storage\purchases.json' -Value '[]' -Encoding UTF8"

powershell -Command "Remove-Item -Path '%SCRIPT_DIR%MediationServer-Python\python\storage\resumes\*' -Recurse -Force -ErrorAction SilentlyContinue"
powershell -Command "Remove-Item -Path '%SCRIPT_DIR%ResumeBell-PHP\storage\invoices\*' -Recurse -Force -ErrorAction SilentlyContinue"

& "C:\Users\Devendra\AppData\Local\Programs\Python\Python312\python.exe" -c "import mysql.connector; conn = mysql.connector.connect(host='localhost', port=3306, user='root', password='', database='resumebell_ai'); cursor = conn.cursor(); cursor.execute('TRUNCATE TABLE candidates'); cursor.execute('TRUNCATE TABLE orders'); conn.commit(); conn.close(); print('[MYSQL RESET OK] Truncated candidates and orders tables!')"

echo.
echo SUCCESS: All MySQL database records and synopses cleared!
echo ResumeBell is now at 0 candidates (Clean Baseline State).
echo.
pause
