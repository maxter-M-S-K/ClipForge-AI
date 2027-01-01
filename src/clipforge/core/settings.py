from pathlib import Path
from PySide6.QtCore import QSettings

APP_ORGANIZATION = "ClipForge"
APP_NAME = "ClipForgeAI"


class AppSettings:
    def __init__(self):
        self.settings = QSettings(APP_ORGANIZATION, APP_NAME)

    def get(self, key: str, default=None):
        return self.settings.value(key, default)

    def set(self, key: str, value):
        self.settings.setValue(key, value)

    @property
    def projects_directory(self) -> Path:
        default = Path.home() / "Videos" / "ClipForge Projects"
        value = self.get("projects_directory", str(default))
        return Path(value).expanduser()

    @projects_directory.setter
    def projects_directory(self, path: str):
        self.set("projects_directory", str(Path(path).expanduser()))

    @property
    def language(self) -> str:
        return str(self.get("language", "en"))

    @language.setter
    def language(self, value: str):
        if value not in {"en", "ar", "fr"}:
            raise ValueError("Unsupported language.")
        self.set("language", value)
