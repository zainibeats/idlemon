"""Data management module for Pokemon data and save files"""
import json
import os
import time
from pathlib import Path

from json_store import write_json_atomic


class DataManager:
    """Manages Pokemon data and save files"""

    def __init__(self, config, logger):
        self.logger = logger
        self.save_data_file = Path(config["save_data_file"])
        self.pokemon_data_files = {
            gen: Path(path)
            for gen, path in config["pokemon_data_files"].items()
        }
        self.pokemon_data_cache = None
        # Set when an unreadable save file could not be moved aside, so later
        # writes do not overwrite the only copy of the player's progress.
        self.save_writes_blocked = False

    def _default_save_data(self):
        """Return an empty save data structure."""
        return {
            "version": 1,
            "shinies": {},
        }

    @staticmethod
    def _validate_save_data(save_data):
        """Raise ValueError when save data does not match the expected shape."""
        if not isinstance(save_data, dict):
            raise ValueError("save data must be a JSON object")

        save_data.setdefault("version", 1)
        # Older saves stored a separate total; it is now derived from counts.
        save_data.pop("total_shiny_found", None)
        if not isinstance(save_data.get("shinies"), dict):
            raise ValueError("shinies must be an object")
        for name, shiny in save_data["shinies"].items():
            if not isinstance(name, str) or not name:
                raise ValueError("shiny names must be non-empty strings")
            if not isinstance(shiny, dict):
                raise ValueError(f"shiny entry for {name} must be an object")
            if not isinstance(shiny.get("rarity"), str):
                raise ValueError(f"rarity for {name} must be a string")
            if not isinstance(shiny.get("count"), int) or shiny["count"] < 1:
                raise ValueError(f"count for {name} must be a positive integer")

    def _backup_path(self):
        """Return a timestamped path for preserving an unreadable save file."""
        timestamp = time.strftime("%Y%m%d-%H%M%S")
        return self.save_data_file.with_name(f"{self.save_data_file.name}.{timestamp}.bak")

    def _reset_save_data(self):
        """Move the unreadable save file aside, then start from empty save data."""
        backup_path = self._backup_path()
        try:
            os.replace(self.save_data_file, backup_path)
        except OSError as e:
            self.logger.log_error(
                f"Could not back up {self.save_data_file}: {e}. "
                "Leaving it untouched; progress will not be saved this session."
            )
            self.save_writes_blocked = True
            return self._default_save_data()

        self.logger.log_warning(
            f"{self.save_data_file} could not be loaded. "
            f"Moved it to {backup_path} and started new save data."
        )
        save_data = self._default_save_data()
        self._write_save_data(save_data)
        return save_data

    def _load_save_data(self):
        """Load save data from JSON, preserving and resetting unreadable files."""
        if self.save_writes_blocked:
            return self._default_save_data()

        if not self.save_data_file.exists():
            save_data = self._default_save_data()
            self._write_save_data(save_data)
            return save_data

        try:
            save_data = json.loads(self.save_data_file.read_text(encoding="utf-8"))
            self._validate_save_data(save_data)
            return save_data
        except (OSError, ValueError) as e:
            self.logger.log_error(f"Error loading save data: {e}")
            return self._reset_save_data()

    def _write_save_data(self, save_data):
        """Atomically write save data to JSON."""
        if self.save_writes_blocked:
            self.logger.log_warning(f"Skipping save: {self.save_data_file} could not be backed up.")
            return
        write_json_atomic(self.save_data_file, save_data, sort_keys=True)

    @staticmethod
    def _total_shinies(save_data):
        """Return the total shiny count as the sum of per-Pokemon counts."""
        return sum(shiny["count"] for shiny in save_data["shinies"].values())

    def load_shiny_count(self):
        """Load total shiny count from save data."""
        return self._total_shinies(self._load_save_data())

    def record_shiny(self, pokemon_name, rarity):
        """Record a shiny encounter in one save and return the new total."""
        save_data = self._load_save_data()
        shinies = save_data["shinies"]
        if pokemon_name in shinies:
            shinies[pokemon_name]["count"] += 1
            shinies[pokemon_name]["rarity"] = rarity
        else:
            shinies[pokemon_name] = {"rarity": rarity, "count": 1}

        self._write_save_data(save_data)
        return self._total_shinies(save_data)

    def get_all_shinies(self):
        """Get all recorded shiny encounters."""
        return self._load_save_data()["shinies"].copy()

    def load_pokemon_data(self):
        """Load and cache Pokemon data from all generation files"""
        if self.pokemon_data_cache is not None:
            return self.pokemon_data_cache

        pokemon_data = {}
        for gen, file_path in self.pokemon_data_files.items():
            try:
                for line in file_path.read_text(encoding="utf-8").splitlines():
                    try:
                        name, rarity = line.strip().split(',')
                        pokemon_data[name] = rarity
                    except ValueError:
                        self.logger.log_error(f"Invalid entry in {file_path}: {line.strip()}")
            except Exception as e:
                self.logger.log_error(f"Error loading Pokemon data for {gen}: {e}")

        self.pokemon_data_cache = pokemon_data
        return pokemon_data
