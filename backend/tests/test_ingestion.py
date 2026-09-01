from io import BytesIO
import zipfile
import pytest
from app.services.ingestion import UnsafeArchive, read_zip

def make_zip(files: dict[str, bytes]) -> bytes:
    stream = BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        for path, content in files.items(): archive.writestr(path, content)
    return stream.getvalue()

def test_reads_supported_text_without_execution():
    payload = make_zip({"src/app.py": b"raise RuntimeError('must never execute')", "image.png": b"\x00binary"})
    files = read_zip(payload, 10, 1000)
    assert [item.path for item in files] == ["src/app.py"]
    assert "must never execute" in files[0].content

def test_rejects_zip_slip():
    with pytest.raises(UnsafeArchive, match="unsafe"):
        read_zip(make_zip({"../escape.py": b"bad"}), 10, 1000)

def test_rejects_zip_bomb_by_declared_size():
    with pytest.raises(UnsafeArchive, match="uncompressed-size"):
        read_zip(make_zip({"large.py": b"x" * 100}), 10, 20)

def test_rejects_too_many_files():
    with pytest.raises(UnsafeArchive, match="file-count"):
        read_zip(make_zip({"a.py": b"a", "b.py": b"b"}), 1, 100)

def test_skips_dependency_and_vcs_directories_without_rejecting_archive():
    files = read_zip(make_zip({"src/app.py": b"print('safe')", "node_modules/pkg/index.js": b"ignored", ".git/config": b"ignored"}), 10, 1000)
    assert [item.path for item in files] == ["src/app.py"]
