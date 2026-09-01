from io import BytesIO
import time
import zipfile

def archive() -> bytes:
    stream = BytesIO()
    with zipfile.ZipFile(stream, "w") as value:
        value.writestr("src/main.py", "from service import hello\nprint(hello)")
        value.writestr("src/service.py", "hello = 'world'")
        value.writestr("tests/test_main.py", "def test_ok(): assert True")
    return stream.getvalue()

def test_upload_analyze_search_and_explain(client):
    response = client.post("/api/repositories", files={"archive": ("demo.zip", archive(), "application/zip")})
    assert response.status_code == 202
    repository_id = response.json()["id"]
    for _ in range(50):
        detail = client.get(f"/api/repositories/{repository_id}").json()
        if detail["status"] == "complete": break
        time.sleep(0.02)
    assert detail["status"] == "complete"
    inventory = client.get(f"/api/repositories/{repository_id}/inventory").json()
    assert inventory == [{"language": "Python", "files": 3, "lines": 4}]
    hits = client.get(f"/api/repositories/{repository_id}/search", params={"q": "hello"}).json()
    assert hits and hits[0]["start_line"] >= 1
    explanation = client.get(f"/api/repositories/{repository_id}/explain", params={"q": "hello"}).json()
    assert explanation["citations"]

def test_rejects_non_zip(client):
    response = client.post("/api/repositories", files={"archive": ("bad.txt", b"hello", "text/plain")})
    assert response.status_code == 415
