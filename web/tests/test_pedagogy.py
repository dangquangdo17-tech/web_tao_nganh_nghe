import sys
import os

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from app.main import app

def test_pedagogy_consultation():
    client = TestClient(app)

    # 1. Candidate applying to HNUE for History and Literature pedagogy
    payload_social_teacher = {
        "exam_scores": {
            "Ngữ văn": 9.0,
            "Lịch sử": 9.5,
            "Địa lý": 8.5,
            "Toán": 8.0,
            "Tiếng Anh": 8.5
        },
        "holland_answers": {
            "R": 10, "I": 20, "A": 25, "S": 50, "E": 20, "C": 15
        },
        "target_school": "HNUE",
        "target_category": "Khoa học Giáo dục",
        "user_interest": "Em mong muốn trở thành giáo viên dạy Lịch sử và Văn tại Đại học Sư phạm Hà Nội"
    }

    res = client.post("/api/consult", json=payload_social_teacher)
    assert res.status_code == 200
    data = res.json()["data"]
    all_recs = data["reach_majors"] + data["target_majors"] + data["safety_majors"]
    assert len(all_recs) > 0, "Expected recommendations for teacher candidate"
    
    # Check that education majors are recommended
    majors_recommended = [r["major_name"] for r in all_recs]
    assert any("Sư phạm" in m or "Giáo dục" in m for m in majors_recommended), "Should recommend Sư phạm / Giáo dục"
    print(f"Pedagogy consultation test passed with {len(all_recs)} recommendations!")

def test_stem_pedagogy_consultation():
    client = TestClient(app)

    # 2. Candidate applying for STEM / Science Teacher
    payload_stem = {
        "exam_scores": {
            "Toán": 9.0,
            "Vật lý": 8.5,
            "Hóa học": 8.5,
            "Sinh học": 8.5
        },
        "holland_answers": {
            "R": 20, "I": 40, "A": 15, "S": 45, "E": 15, "C": 15
        },
        "target_category": "Khoa học Giáo dục",
        "user_interest": "Em muốn học ngành Sư phạm Khoa học Tự nhiên dạy môn KHTN cấp 2"
    }

    res = client.post("/api/consult", json=payload_stem)
    assert res.status_code == 200
    data = res.json()["data"]
    all_recs = data["reach_majors"] + data["target_majors"] + data["safety_majors"]
    assert len(all_recs) > 0
    khtn_majors = [r for r in all_recs if "Khoa học Tự nhiên" in r["major_name"] or "Sư phạm Toán" in r["major_name"]]
    assert len(khtn_majors) > 0, "Expected Sư phạm Khoa học Tự nhiên / Toán to be recommended"
    print("STEM Pedagogy consultation test passed!")

if __name__ == "__main__":
    test_pedagogy_consultation()
    test_stem_pedagogy_consultation()
    print("ALL PEDAGOGY TESTS PASSED SUCCESSFULLY!")
