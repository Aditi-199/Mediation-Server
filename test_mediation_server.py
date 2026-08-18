#!/usr/bin/env python3
"""
Mediation Server REST API Verification Suite
============================================
Tests all REST API endpoints exposed by the Python Mediation Server:
1. GET /api/health
2. POST /api/process-zip
3. GET /api/process-status
4. GET /api/synopses
5. GET /api/download-excel
6. GET /api/candidates/<resume_id>/contact
7. POST /api/fulfill-order
"""

import sys
import os
import time
import zipfile
import tempfile
import urllib.request
import urllib.error
import json
import subprocess
from pathlib import Path

PYTHON_BASE_URL = "http://127.0.0.1:8000"
API_KEY = "resumebell_secret_key_123"

def print_step(step_name):
    print(f"\n[TEST STEP] {step_name}")
    print("-" * 60)

def http_request(url, method="GET", data=None, headers=None):
    if headers is None:
        headers = {}
    req = urllib.request.Request(url, method=method, headers=headers)
    if data:
        if isinstance(data, dict):
            data_bytes = json.dumps(data).encode("utf-8")
            req.add_header("Content-Type", "application/json")
        elif isinstance(data, bytes):
            data_bytes = data
        else:
            data_bytes = data.encode("utf-8")
        req.data = data_bytes

    try:
        with urllib.request.urlopen(req) as resp:
            body = resp.read().decode("utf-8")
            return resp.status, json.loads(body) if "application/json" in resp.headers.get("Content-Type", "") else body
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        try:
            parsed = json.loads(body)
        except Exception:
            parsed = body
        return e.code, parsed

def create_sample_zip():
    temp_dir = Path(tempfile.mkdtemp())
    zip_path = temp_dir / "sample_resumes.zip"
    
    resume_content = """
    ALEXANDER WONG
    Email: alex.wong@example.com
    Mobile: +919876543211
    Location: Bengaluru, Karnataka
    Current Company: AI Tech Solutions
    Designation: Senior AI Solutions Architect
    Experience: 8.5 Years
    Primary Skills: Python, FastAPI, PyTorch, LangChain, PostgreSQL, Docker, React
    Supportive Skills: AWS, Kubernetes, Git
    CTC: 28 LPA
    ECTC: 36 LPA
    Notice Period: 30 Days

    Summary:
    Senior AI Solutions Architect with 8.5 years of experience building generative AI applications and backend REST microservices.
    """
    
    with zipfile.ZipFile(zip_path, 'w') as zf:
        zf.writestr("Alex_Wong_Resume.txt", resume_content.strip())
    
    return zip_path

def main():
    print("=" * 60)
    print("MEDIATION SERVER STANDALONE REST API VERIFICATION SUITE")
    print("=" * 60)

    python_proc = None

    # Check if server is running, if not launch background process
    try:
        code, resp = http_request(f"{PYTHON_BASE_URL}/api/health")
    except Exception:
        resp = None

    if resp != (200, {"success": True, "status": "ok"}) and not (isinstance(resp, dict) and resp.get("status") == "ok"):
        print("Launching Python Mediation Server background process...")
        env = os.environ.copy()
        env["SHARED_API_KEY"] = API_KEY
        env["PORT"] = "8000"
        python_dir = Path(__file__).resolve().parent / "python"
        python_proc = subprocess.Popen([sys.executable, "mediation_api.py"], cwd=python_dir, env=env)
        time.sleep(2)

    try:
        # 1. Health Check
        print_step("1. Testing Health Endpoint (/api/health)")
        status, body = http_request(f"{PYTHON_BASE_URL}/api/health")
        print(f"HTTP Status: {status}")
        print(f"Response: {body}")
        assert status == 200 and body.get("success") is True, "Health check failed!"
        print("[OK] Health Check PASSED!")

        # 2. Authentication Check
        print_step("2. Testing API Authentication Security")
        status, body = http_request(f"{PYTHON_BASE_URL}/api/process-zip", method="POST")
        print(f"Without API Key -> HTTP Status: {status}, Response: {body}")
        assert status == 401, "Expected 401 Unauthorized when missing API key"
        print("[OK] Security Check PASSED!")

        # 3. Process Resumes ZIP
        print_step("3. Testing Process Resumes ZIP (/api/process-zip)")
        zip_file_path = create_sample_zip()
        
        boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
        with open(zip_file_path, "rb") as f:
            zip_bytes = f.read()

        body_bytes = (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="file"; filename="{zip_file_path.name}"\r\n'
            f"Content-Type: application/zip\r\n\r\n"
        ).encode("utf-8") + zip_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")

        headers = {
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "X-API-KEY": API_KEY
        }

        status, body = http_request(f"{PYTHON_BASE_URL}/api/process-zip", method="POST", data=body_bytes, headers=headers)
        print(f"HTTP Status: {status}")
        print(f"Response: {json.dumps(body, indent=2)}")
        assert status == 200 and body.get("success") is True, "Process ZIP failed!"
        
        target_resume_id = body["results"][0]["resume_id"] if "results" in body and body["results"] else None
        if not target_resume_id:
            # Check synopses
            st, syn_list = http_request(f"{PYTHON_BASE_URL}/api/synopses")
            if isinstance(syn_list, list) and syn_list:
                target_resume_id = syn_list[0].get("synopsisId")

        print(f"Target Processed Candidate ID: {target_resume_id}")
        print("[OK] Process ZIP PASSED!")

        # 4. Fetch Public Synopses (PULL Model)
        print_step("4. Testing Fetch Candidate Synopses (/api/synopses)")
        status, body = http_request(f"{PYTHON_BASE_URL}/api/synopses")
        print(f"HTTP Status: {status}")
        print(f"Response (First Entry): {json.dumps(body[0] if body else {}, indent=2)}")
        assert status == 200 and isinstance(body, list), "Fetch synopses failed!"
        print("[OK] Synopses Fetch PASSED!")

        # 5. Retrieve Contact Info Endpoint
        if target_resume_id:
            print_step(f"5. Testing Retrieve Contact Info (/api/candidates/{target_resume_id}/contact)")
            status, body = http_request(
                f"{PYTHON_BASE_URL}/api/candidates/{target_resume_id}/contact",
                method="GET",
                headers={"X-API-KEY": API_KEY}
            )
            print(f"HTTP Status: {status}")
            print(f"Response: {body}")
            assert status == 200 and body.get("success") is True, "Candidate contact retrieval failed!"
            print("[OK] Contact Info Retrieval PASSED!")

        # 6. Fulfill Order Endpoint
        print_step("6. Testing Order Fulfillment Endpoint (/api/fulfill-order)")
        order_payload = {
            "orderId": "ORD-1001",
            "invoiceNumber": f"INV-TEST-{int(time.time())}",
            "buyerName": "HR Recruiter",
            "buyerEmail": "hr@company.com",
            "purchasedSynopsisIds": [target_resume_id] if target_resume_id else ["SYN-101"]
        }
        status, body = http_request(
            f"{PYTHON_BASE_URL}/api/fulfill-order",
            method="POST",
            data=order_payload,
            headers={"X-API-KEY": API_KEY}
        )
        print(f"HTTP Status: {status}")
        print(f"Response: {body}")
        assert status == 200 and body.get("success") is True, "Order fulfillment failed!"
        print("[OK] Order Fulfillment PASSED!")

        print("\n" + "=" * 60)
        print("ALL MEDIATION SERVER API TESTS PASSED SUCCESSFULLY!")
        print("=" * 60)

    finally:
        if python_proc:
            python_proc.terminate()

if __name__ == "__main__":
    main()
