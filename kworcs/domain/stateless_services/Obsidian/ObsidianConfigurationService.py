import json
import secrets
import time
from dataclasses import dataclass
from pathlib import Path

from kworcs.application.ApplicationServices.EnvironmentPaths import EnvironmentPaths
from kworcs.infrastructure.config.AppConfig import AppConfig

@dataclass(frozen=True)
class ObsidianConfigurationService:
    config: AppConfig
    env_paths: EnvironmentPaths

    def vault_registered(self) -> bool:
        if not self.obsidian_json.exists(): return False

        try:
            with self.obsidian_json.open("r", encoding="utf-8") as f:
                data = json.load(f)

            vaults = data.get("vaults", {})
            target = self.vaultpath.resolve()

            for vault in vaults.values():
                try:
                    if Path(vault["path"]).resolve() == target: return True
                except Exception:
                    continue

        except Exception:
            return False

        return False

    def register_vault(self) -> None:
        self.ensure_vault_directory_exists()
        self.ensure_obsidian_config_exists()

        if self.vault_registered():
            return

        with self.obsidian_json.open("r", encoding="utf-8") as f:
            data = json.load(f)

        vaults = data.setdefault("vaults", {})

        vaults[self.generate_vault_id(vaults)] = {
            "path": str(self.vaultpath.resolve()),
            "ts": int(time.time() * 1000),
            "open": False,
        }

        with self.obsidian_json.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def ensure_vault_directory_exists(self) -> None:
        self.vaultpath.mkdir(parents=True, exist_ok=True)

    def ensure_obsidian_config_exists(self) -> None:
        if self.obsidian_json.exists():
            return

        self.obsidian_json.parent.mkdir(parents=True, exist_ok=True)

        with self.obsidian_json.open("w", encoding="utf-8") as f:
            json.dump({"vaults": {}}, f, indent=2)

    def generate_vault_id(self, vaults: dict) -> str:
        while True:
            vault_id = secrets.token_hex(8)

            if vault_id not in vaults:
                return vault_id

    @property
    def obsidian_json(self) -> Path:
        return Path.home() / ".config" / "obsidian" / "obsidian.json"

    @property
    def vaultpath(self) -> Path:
        return (
            Path(self.env_paths.application_data_dir)
            / self.config.obsidian_vault_name
        )
