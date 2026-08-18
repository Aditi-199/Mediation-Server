#!/usr/bin/env python3
"""
3-Candidate End-to-End Real Upload & Technology Verification Script
===================================================================
"""

import os
import json
import time
import zipfile
import tempfile
import urllib.request
from pathlib import Path

API_KEY = "resumebell_secret_key_123"
PYTHON_BASE_URL = "http://127.0.0.1:8000"

def create_3_resumes_zip():
    temp_dir = Path(tempfile.mkdtemp())
    zip_path = temp_dir / "3_real_candidates.zip"

    resumes = {
        "Vikram_Sharma_Resume.txt": """
        VIKRAM SHARMA
        Email: vikram.sharma.cloud@example.com
        Mobile: +919811122334
        Location: Delhi, India
        Designation: Cloud DevOps Architect
        Experience: 12.5 Years
        Primary Skills: AWS, Kubernetes, Terraform, Docker, CI/CD, Python, Linux
        Supportive Skills: Jenkins, Ansible, Prometheus, Grafana
        CTC: 32 LPA
        ECTC: 42 LPA
        Notice Period: 60 Days

        Summary:
        Cloud DevOps Architect with 12.5 years of expertise designing multi-region cloud infrastructure, automated CI/CD pipelines, and Kubernetes clusters.
        """,
        "Priya_Nair_Resume.txt": """
        PRIYA NAIR
        Email: priya.nair.ux@example.com
        Mobile: +919744455667
        Location: Chennai, Tamil Nadu
        Designation: Lead UI/UX Product Designer
        Experience: 5.0 Years
        Primary Skills: Figma, Adobe XD, User Research, Wireframing, Prototyping, Design Systems
        Supportive Skills: HTML, CSS, Tailwind, Usability Testing
        CTC: 16 LPA
        ECTC: 22 LPA
        Notice Period: 15 Days

        Summary:
        Lead UI/UX Product Designer with 5.0 years of experience shaping intuitive digital user experiences and enterprise design systems.
        """,
        "Rahul_Verma_Resume.txt": """
        RAHUL VERMA
        Email: rahul.verma.data@example.com
        Mobile: +919633322110
        Location: Pune, Maharashtra
        Designation: Data Engineering Lead
        Experience: 8.0 Years
        Primary Skills: PySpark, Databricks, Snowflake, SQL, Python, Apache Kafka
        Supportive Skills: Airflow, AWS S3, Redshift, DBT
        CTC: 28 LPA
        ECTC: 38 LPA
        Notice Period: 30 Days

        Summary:
        Data Engineering Lead with 8.0 years of experience building high-throughput real-time data pipelines and cloud data warehouses.
        """
    }

    with zipfile.ZipFile(zip_path, "w") as zf:
        for filename, content in resumes.items():
            zf.writestr(filename, content.strip())

    return zip_path

def main():
    # Reset storage candidates.json to empty
    storage_file = Path(__file__).resolve().parent / "MediationServer-Python" / "python" / "storage" / "candidates.json"
    if storage_file.exists():
        with open(storage_file, "w", encoding="utf-8") as f:
            json.dump({}, f)

    zip_path = create_3_resumes_zip()

    # Upload ZIP via multipart/form-data
    boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
    with open(zip_path, "rb") as f:
        zip_bytes = f.read()

    body_bytes = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{zip_path.name}"\r\n'
        f"Content-Type: application/zip\r\n\r\n"
    ).encode("utf-8") + zip_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")

    req = urllib.request.Request(
        f"{PYTHON_BASE_URL}/api/process-zip",
        method="POST",
        data=body_bytes,
        headers={
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "X-API-KEY": API_KEY
        }
    )

    with urllib.request.urlopen(req) as resp:
        upload_resp = json.loads(resp.read().decode("utf-8"))

    print("\n[UPLOAD RESULT]")
    print(json.dumps(upload_resp, indent=2))

    # Poll status until done
    for _ in range(10):
        time.sleep(0.5)
        req_st = urllib.request.Request(f"{PYTHON_BASE_URL}/api/process-status")
        with urllib.request.urlopen(req_st) as resp_st:
            st = json.loads(resp_st.read().decode("utf-8"))
            if not st.get("is_processing", False):
                break

    # Fetch GET /api/synopses
    req_syn = urllib.request.Request(f"{PYTHON_BASE_URL}/api/synopses")
    with urllib.request.urlopen(req_syn) as resp_syn:
        synopses = json.loads(resp_syn.read().decode("utf-8"))

    print("\n[ACTUAL GET /api/synopses JSON RESPONSE]")
    print(json.dumps(synopses, indent=2))

    # Verify technologies detected
    techs = [s.get("technology") for s in synopses]
    print(f"\n[DETECTED PRIMARY TECHNOLOGIES]: {techs}")

if __name__ == "__main__":
    main()
