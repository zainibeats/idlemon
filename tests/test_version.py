import paths
import version


def test_app_version_matches_version_file():
    expected = (paths.PROJECT_ROOT / "VERSION").read_text(encoding="utf-8").strip()
    assert version.APP_VERSION == expected


def test_missing_version_file_falls_back(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "PROJECT_ROOT", tmp_path)
    assert version._read_version() == "unknown"
