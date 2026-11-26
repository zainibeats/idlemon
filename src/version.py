"""Application version, read from the VERSION file at the app root."""
import paths


def _read_version():
    try:
        return (paths.PROJECT_ROOT / "VERSION").read_text(encoding="utf-8").strip() or "unknown"
    except OSError:
        return "unknown"


APP_VERSION = _read_version()
