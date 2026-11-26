import json

from data_manager import DataManager


class StubLogger:
    def __init__(self):
        self.errors = []
        self.warnings = []

    def log_error(self, message):
        self.errors.append(message)

    def log_warning(self, message):
        self.warnings.append(message)


def _config(tmp_path, pokemon_files):
    return {
        "save_data_file": str(tmp_path / "save_data.json"),
        "pokemon_data_files": {name: str(path) for name, path in pokemon_files.items()},
    }


def test_record_shiny_updates_count_and_collection_in_one_save(tmp_path):
    data_file = tmp_path / "gen1.txt"
    data_file.write_text("Bulbasaur,Very Common\n", encoding="utf-8")
    manager = DataManager(_config(tmp_path, {"gen1": data_file}), StubLogger())

    assert manager.record_shiny("Bulbasaur", "Very Common") == 1

    assert manager.load_shiny_count() == 1
    assert json.loads((tmp_path / "save_data.json").read_text(encoding="utf-8")) == {
        "version": 1,
        "shinies": {"Bulbasaur": {"rarity": "Very Common", "count": 1}},
    }


def test_shiny_collection_aggregates_and_round_trips(tmp_path):
    data_file = tmp_path / "gen1.txt"
    data_file.write_text("Bulbasaur,Very Common\n", encoding="utf-8")
    manager = DataManager(_config(tmp_path, {"gen1": data_file}), StubLogger())

    manager.record_shiny("Bulbasaur", "Very Common")
    manager.record_shiny("Bulbasaur", "Very Common")
    manager.record_shiny("Charmander", "Common")

    reloaded = DataManager(_config(tmp_path, {"gen1": data_file}), StubLogger())

    assert reloaded.get_all_shinies() == {
        "Bulbasaur": {"rarity": "Very Common", "count": 2},
        "Charmander": {"rarity": "Common", "count": 1},
    }


def test_shiny_total_is_derived_and_legacy_total_dropped(tmp_path):
    save_file = tmp_path / "save_data.json"
    save_file.write_text(
        json.dumps({
            "version": 1,
            "total_shiny_found": 99,
            "shinies": {"Bulbasaur": {"rarity": "Very Common", "count": 2}},
        }),
        encoding="utf-8",
    )
    manager = DataManager(_config(tmp_path, {}), StubLogger())

    assert manager.load_shiny_count() == 2
    assert manager.record_shiny("Charmander", "Common") == 3
    assert "total_shiny_found" not in json.loads(save_file.read_text(encoding="utf-8"))


def test_load_pokemon_data_skips_invalid_lines_and_caches(tmp_path):
    data_file = tmp_path / "gen1.txt"
    data_file.write_text(
        "Bulbasaur,Very Common\nInvalid line\nCharmander,Common\n",
        encoding="utf-8",
    )
    logger = StubLogger()
    manager = DataManager(_config(tmp_path, {"gen1": data_file}), logger)

    first_load = manager.load_pokemon_data()
    data_file.write_text("Squirtle,Common\n", encoding="utf-8")

    assert first_load == {"Bulbasaur": "Very Common", "Charmander": "Common"}
    assert manager.load_pokemon_data() is first_load
    assert any("Invalid entry" in message for message in logger.errors)


def test_corrupt_save_file_is_backed_up_before_reset(tmp_path):
    save_file = tmp_path / "save_data.json"
    save_file.write_text("{not json", encoding="utf-8")
    logger = StubLogger()
    manager = DataManager(_config(tmp_path, {}), logger)

    assert manager.load_shiny_count() == 0

    backups = list(tmp_path.glob("save_data.json.*.bak"))
    assert len(backups) == 1
    assert backups[0].read_text(encoding="utf-8") == "{not json"
    assert json.loads(save_file.read_text(encoding="utf-8")) == {"version": 1, "shinies": {}}
    assert logger.errors and logger.warnings


def test_unreadable_save_file_is_left_untouched(tmp_path, monkeypatch):
    save_file = tmp_path / "save_data.json"
    original = json.dumps({"version": 1, "total_shiny_found": 5, "shinies": {}})
    save_file.write_text(original, encoding="utf-8")
    manager = DataManager(_config(tmp_path, {}), StubLogger())

    def fail(*args, **kwargs):
        raise OSError("locked")

    monkeypatch.setattr(type(save_file), "read_text", fail)
    monkeypatch.setattr("data_manager.os.replace", fail)

    assert manager.load_shiny_count() == 0
    manager.record_shiny("Bulbasaur", "Very Common")

    monkeypatch.undo()
    assert save_file.read_text(encoding="utf-8") == original
    assert not list(tmp_path.glob("*.bak"))
