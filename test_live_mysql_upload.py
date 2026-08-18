import mysql.connector
import urllib.request
import json
import zipfile
import tempfile
from pathlib import Path

# Connect to MySQL database resumebell
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="resumebell"
)
cursor = conn.cursor(dictionary=True)

cursor.execute("SELECT COUNT(*) as cnt FROM candidates")
before_count = cursor.fetchone()["cnt"]
print(f"Candidates count in MySQL BEFORE upload: {before_count}")

# Create a candidate resume ZIP file
temp_dir = Path(tempfile.mkdtemp())
zip_path = temp_dir / "candidate_test.zip"

content = """
NHA TRANG PHAM
Email: nhapham.test@example.com
Mobile: +919876500123
Location: Gurgaon, Haryana
Designation: Lead DevOps Engineer
Experience: 7.0 Years
Primary Skills: Docker, Kubernetes, Terraform, Python, CI/CD, AWS
CTC: 25 LPA
ECTC: 32 LPA
Notice Period: 15 Days

Summary:
Lead DevOps Engineer with 7 years experience implementing cloud automation and containerization.
"""

with zipfile.ZipFile(zip_path, 'w') as zf:
    zf.writestr("Nha_Pham_Resume.txt", content.strip())

boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
with open(zip_path, "rb") as f:
    zip_bytes = f.read()

body_bytes = (
    f"--{boundary}\r\n"
    f'Content-Disposition: form-data; name="file"; filename="{zip_path.name}"\r\n'
    f"Content-Type: application/zip\r\n\r\n"
).encode("utf-8") + zip_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")

headers = {
    "Content-Type": f"multipart/form-data; boundary={boundary}",
    "X-API-KEY": "resumebell_secret_key_123"
}

req = urllib.request.Request("http://127.0.0.1:8000/api/process-zip", data=body_bytes, headers=headers, method="POST")

try:
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode("utf-8"))
        print("\nUpload API Response:", json.dumps(res, indent=2))
except Exception as e:
    print("Upload error:", e)

cursor.execute("SELECT COUNT(*) as cnt FROM candidates")
after_count = cursor.fetchone()["cnt"]
print(f"\nCandidates count in MySQL AFTER upload: {after_count}")

cursor.execute("SELECT id, resume_id, name, email, designation, location FROM candidates ORDER BY id DESC LIMIT 2")
rows = cursor.fetchall()
print("\nLatest Candidates in MySQL database:")
for r in rows:
    print(r)

cursor.close()
conn.close()
