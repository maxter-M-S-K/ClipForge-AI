import json
import re
from pathlib import Path
from clipforge.core.models import VideoProject


def safe_folder_name(name: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*]', "_", name.strip())
    cleaned = cleaned.strip(". ")
    return cleaned[:80] or "Untitled Project"


class ProjectStore:
    def __init__(self, root_directory: str | Path):
        self.root = Path(root_directory).expanduser()
        self.root.mkdir(parents=True, exist_ok=True)

    def create_project(self, name: str, source_url: str) -> VideoProject:
        folder_name = safe_folder_name(name)
        project = VideoProject.create(name.strip() or "Untitled Project", source_url, "")
        project_dir = self.root / f"{folder_name}_{project.id[:8]}"
        for subfolder in ("source", "transcripts", "clips", "exports", "models", "logs"):
            (project_dir / subfolder).mkdir(parents=True, exist_ok=True)
        project.directory = str(project_dir)
        self.save_project(project)
        return project

    def save_project(self, project: VideoProject) -> Path:
        project_dir = Path(project.directory)
        project_dir.mkdir(parents=True, exist_ok=True)
        target = project_dir / "project.json"
        temporary = project_dir / "project.json.tmp"
        temporary.write_text(
            json.dumps(project.to_dict(), indent=4, ensure_ascii=False),
            encoding="utf-8",
        )
        temporary.replace(target)
        return target

    def load_project(self, project_file: str | Path) -> dict:
        path = Path(project_file)
        if path.is_dir():
            path = path / "project.json"
        if not path.exists():
            raise FileNotFoundError(f"Project file not found: {path}")
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        required = {"id", "name", "source_url", "directory"}
        missing = required - data.keys()
        if missing:
            raise ValueError(f"Invalid project file. Missing: {missing}")
        return data

    def list_projects(self) -> list[dict]:
        projects = []
        for project_file in self.root.glob("*/project.json"):
            try:
                projects.append(self.load_project(project_file))
            except (OSError, ValueError, json.JSONDecodeError):
                continue
        return sorted(projects, key=lambda item: item.get("created_at", ""), reverse=True)
