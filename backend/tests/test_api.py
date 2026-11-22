import io
import pytest
from starlette.testclient import TestClient
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

from app.main import app, init_db
from app.db.base import Base
from app.db.session import engine

# Initialize database schema for tests
init_db()
Base.metadata.create_all(bind=engine)

client = TestClient(app)


def _generate_sample_pdf_bytes() -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=letter)
    c.drawString(100, 750, "Sample Document for Qalivo Testing")
    c.drawString(100, 720, "This is paragraph text inside the generated PDF.")
    c.drawString(100, 690, "1. Item one in a list")
    c.drawString(100, 660, "2. Item two in a list")
    c.showPage()
    c.save()
    return buf.getvalue()


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["app"] == "Qalivo"
    assert data["status"] == "operational"


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_list_styles_endpoint():
    response = client.get("/api/v1/styles")
    assert response.status_code == 200
    styles = response.json()
    assert isinstance(styles, list)
    assert len(styles) >= 4
    style_ids = [s["id"] for s in styles]
    assert "neat" in style_ids
    assert "casual" in style_ids


def test_auth_workflow():
    import uuid
    random_email = f"user_{uuid.uuid4().hex[:8]}@example.com"

    # Register
    reg_res = client.post("/api/v1/auth/register", json={
        "email": random_email,
        "password": "StrongPassword123!",
    })
    assert reg_res.status_code == 200
    token_data = reg_res.json()
    assert "access_token" in token_data
    assert token_data["user"]["email"] == random_email

    # Login
    login_res = client.post("/api/v1/auth/login", json={
        "email": random_email,
        "password": "StrongPassword123!",
    })
    assert login_res.status_code == 200
    assert "access_token" in login_res.json()


def test_full_document_conversion_and_download():
    # 1. Upload valid PDF
    pdf_bytes = _generate_sample_pdf_bytes()
    upload_res = client.post(
        "/api/v1/upload",
        files={"file": ("test_lecture.pdf", pdf_bytes, "application/pdf")},
    )
    assert upload_res.status_code == 200
    upload_data = upload_res.json()
    doc_id = upload_data["id"]
    assert doc_id is not None
    assert upload_data["pageCount"] >= 1

    # 2. Convert to handwriting
    convert_res = client.post(
        "/api/v1/convert",
        json={
            "document_id": doc_id,
            "settings": {
                "engine": "font",
                "style": "neat",
                "inkColor": "blue",
                "paper": "ruled",
                "fontSize": 18,
                "lineSpacing": 1.8,
            },
        },
    )
    assert convert_res.status_code == 200
    job_data = convert_res.json()
    job_id = job_data["id"]
    assert job_id is not None

    # 3. Check job status
    job_res = client.get(f"/api/v1/jobs/{job_id}")
    assert job_res.status_code == 200
    status_data = job_res.json()
    assert status_data["status"] in ("completed", "processing", "pending")

    # 4. If completed, test compression and download
    if status_data["status"] == "completed":
        # Test download
        dl_res = client.get(f"/api/v1/download/{job_id}")
        assert dl_res.status_code == 200
        assert dl_res.headers["content-type"] == "application/pdf"
        assert len(dl_res.content) > 1000

        # Test compression
        comp_res = client.post("/api/v1/compress", json={"job_id": job_id, "mode": "balanced"})
        assert comp_res.status_code == 200
        comp_data = comp_res.json()
        assert comp_data["compressed_size"] > 0

    # 5. Check history endpoint
    hist_res = client.get("/api/v1/history")
    assert hist_res.status_code == 200
    history_items = hist_res.json()
    assert len(history_items) >= 1
