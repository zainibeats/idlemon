# Development Guide

This guide covers local development for IdleMon `0.3.0`.

## Requirements

- Python 3.10 or later
- A virtual environment is recommended

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

## Run From Source

Run from the repository root:

```bash
python src/main.py
```

## Tests

```bash
python -m pytest
```

GitHub Actions (`.github/workflows/tests.yml`) runs the same suite headless on Linux and Windows on every push and pull request to `main`.

## Project Layout

- `src/main.py`: application entrypoint and top-level wiring
- `src/paths.py`: portable app, config, log, and asset path helpers
- `src/config_loader.py`: config loading, validation, and startup directory creation
- `src/game_controller.py`: encounter loop, timer loop, and shiny logic
- `src/ui_manager.py`: main window UI and borderless mode behavior
- `src/settings_dialog.py`: settings dialog and config persistence
- `src/collection_window.py`: shiny collection UI
- `src/data_manager.py`: shiny count persistence and Pokemon data loading
- `src/json_store.py`: atomic JSON file writes shared by settings and save data
- `src/logger.py`: error logging and shiny encounter history
- `main.spec`: Windows portable one-folder PyInstaller build
- `assets/`: bundled images, sounds, gifs, and Pokemon data

## Configuration Notes

- `config/config.json` stores only user-facing settings.
- Runtime save data and logs are written under `config/` to preserve the portable Windows layout.
- Asset paths are resolved from the project root in source mode and from the executable folder in packaged mode.

## Linux

Use [linux-setup.md](linux-setup.md) for source-run instructions and Linux troubleshooting.
