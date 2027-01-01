import json
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QListWidget, QListWidgetItem, QFileDialog, QMessageBox,
    QGroupBox, QFormLayout, QStatusBar, QComboBox, QProgressBar,
)

from clipforge.core.settings import AppSettings
from clipforge.core.project_store import ProjectStore
from clipforge.core.url_validation import validate_video_url
from clipforge.ui.download_worker import DownloadWorker


class MainWindow(QMainWindow):
    MAX_SIMULTANEOUS_DOWNLOADS = 2

    def __init__(self):
        super().__init__()
        self.settings = AppSettings()
        self.store = ProjectStore(self.settings.projects_directory)
        self.pending_downloads = []
        self.active_downloads = {}
        self.worker_refs = set()
        self.download_task_widgets = {}
        self.setWindowTitle("ClipForge AI")
        self.resize(1100, 760)
        self.setMinimumSize(850, 620)
        self._build_ui()
        self.refresh_projects()

    def _build_ui(self):
        central = QWidget()
        layout = QVBoxLayout(central)

        title = QLabel("ClipForge AI")
        title.setStyleSheet("font-size: 28px; font-weight: bold; padding: 12px;")
        layout.addWidget(title)
        intro = QLabel(
            "Create video projects, download authorized source videos, "
            "and prepare them for the upcoming AI workflow."
        )
        intro.setWordWrap(True)
        layout.addWidget(intro)

        group = QGroupBox("New video project")
        form = QFormLayout(group)
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Paste a supported video URL")
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Project name")
        form.addRow("Video URL:", self.url_input)
        form.addRow("Project name:", self.name_input)
        create = QPushButton("Create project")
        create.clicked.connect(self.create_project)
        form.addRow(create)
        layout.addWidget(group)

        row = QHBoxLayout()
        self.directory_label = QLabel(f"Projects folder: {self.settings.projects_directory}")
        self.directory_label.setWordWrap(True)
        choose = QPushButton("Change folder")
        choose.clicked.connect(self.choose_projects_folder)
        row.addWidget(self.directory_label, 1)
        row.addWidget(choose)
        layout.addLayout(row)

        projects_group = QGroupBox("Your projects")
        projects_layout = QVBoxLayout(projects_group)
        self.projects_list = QListWidget()
        self.projects_list.itemDoubleClicked.connect(self.open_project_details)
        projects_layout.addWidget(self.projects_list)

        project_actions = QHBoxLayout()
        refresh = QPushButton("Refresh projects")
        refresh.clicked.connect(self.refresh_projects)
        project_actions.addWidget(refresh)

        self.quality_combo = QComboBox()
        self.quality_combo.addItem("Best available", "best")
        self.quality_combo.addItem("Up to 1080p", "1080p")
        self.quality_combo.addItem("Up to 720p", "720p")
        project_actions.addWidget(QLabel("Download quality:"))
        project_actions.addWidget(self.quality_combo)

        self.download_button = QPushButton("Download source")
        self.download_button.clicked.connect(self.queue_selected_download)
        project_actions.addWidget(self.download_button)

        self.cancel_button = QPushButton("Cancel selected download")
        self.cancel_button.clicked.connect(self.cancel_selected_download)
        project_actions.addWidget(self.cancel_button)
        projects_layout.addLayout(project_actions)

        self.download_status = QLabel("Downloads: idle (maximum 2 at a time)")
        projects_layout.addWidget(self.download_status)
        self.download_tasks_list = QListWidget()
        self.download_tasks_list.setMaximumHeight(130)
        projects_layout.addWidget(self.download_tasks_list)

        layout.addWidget(projects_group, 1)

        engines = QGroupBox("Processing engines")
        engine_row = QHBoxLayout(engines)
        for text in (
            "yt-dlp downloader: connected",
            "TinyASR: not connected",
            "Qwen: not connected",
            "FFmpeg renderer: not connected",
        ):
            label = QLabel(text)
            label.setStyleSheet(
                "color: #238636;" if text.startswith("yt-dlp")
                else "color: #b07820;"
            )
            engine_row.addWidget(label)
        layout.addWidget(engines)

        self.setCentralWidget(central)
        status = QStatusBar()
        status.showMessage("Ready")
        self.setStatusBar(status)

    def create_project(self):
        url = self.url_input.text().strip()
        name = self.name_input.text().strip()
        valid, platform = validate_video_url(url)
        if not valid:
            QMessageBox.warning(self, "Invalid URL", platform)
            return
        if not name:
            name = f"{platform} Project"
        try:
            project = self.store.create_project(name, url)
        except OSError as exc:
            QMessageBox.critical(self, "Project creation failed", str(exc))
            return
        self.refresh_projects()
        for index in range(self.projects_list.count()):
            item = self.projects_list.item(index)
            if item.data(Qt.ItemDataRole.UserRole).get("id") == project.id:
                self.projects_list.setCurrentItem(item)
                break
        self.url_input.clear()
        self.name_input.clear()
        self.statusBar().showMessage(f"Created: {project.name}", 5000)

    def choose_projects_folder(self):
        if self.active_downloads or self.pending_downloads:
            QMessageBox.warning(
                self, "Downloads active",
                "Wait until queued and active downloads finish before changing the projects folder."
            )
            return
        selected = QFileDialog.getExistingDirectory(
            self, "Choose projects folder", str(self.settings.projects_directory)
        )
        if not selected:
            return
        self.settings.projects_directory = selected
        self.store = ProjectStore(selected)
        self.directory_label.setText(f"Projects folder: {selected}")
        self.refresh_projects()

    def refresh_projects(self):
        selected_id = None
        current = self.projects_list.currentItem()
        if current:
            selected_id = current.data(Qt.ItemDataRole.UserRole).get("id")

        self.projects_list.clear()
        for project in self.store.list_projects():
            state = project.get("status", "created")
            label = f"{project['name']}  |  {state}"
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, project)
            self.projects_list.addItem(item)
            if project.get("id") == selected_id:
                self.projects_list.setCurrentItem(item)

    def _selected_project(self):
        item = self.projects_list.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def _write_project_fields(self, project: dict, **fields):
        project_file = Path(project["directory"]) / "project.json"
        data = self.store.load_project(project_file)
        data.update(fields)
        temporary = project_file.with_suffix(".json.tmp")
        temporary.write_text(
            json.dumps(data, indent=4, ensure_ascii=False),
            encoding="utf-8",
        )
        temporary.replace(project_file)

    def _release_worker(self, worker):
        self.worker_refs.discard(worker)
        worker.deleteLater()

    def _add_download_task(self, request: dict):
        item = QListWidgetItem(self.download_tasks_list)
        row = QWidget()
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(4, 2, 4, 2)
        label = QLabel(request["name"] + ": waiting in queue")
        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setValue(0)
        row_layout.addWidget(label, 2)
        row_layout.addWidget(bar, 3)
        item.setSizeHint(row.sizeHint())
        self.download_tasks_list.addItem(item)
        self.download_tasks_list.setItemWidget(item, row)
        self.download_task_widgets[request["id"]] = {"label": label, "bar": bar}

    def _set_download_task_state(self, project_id: str, state: str, percent: int):
        task = self.download_task_widgets.get(project_id)
        if not task:
            return
        task["label"].setText(task["label"].text().split(":")[0] + ": " + state)
        task["bar"].setRange(0, 100)
        task["bar"].setValue(percent)

    def queue_selected_download(self):
        project = self._selected_project()
        if not project:
            QMessageBox.information(self, "Select a project", "Select a project first.")
            return

        project_id = project["id"]
        if project_id in self.active_downloads or any(
            item["id"] == project_id for item in self.pending_downloads
        ):
            QMessageBox.information(
                self, "Already queued",
                "This project's download is already active or waiting in the queue."
            )
            return

        request = {
            "id": project_id,
            "name": project["name"],
            "url": project["source_url"],
            "output": str(Path(project["directory"]) / "source"),
            "quality": self.quality_combo.currentData(),
            "project": project,
        }
        self.pending_downloads.append(request)
        self._add_download_task(request)
        self._write_project_fields(project, status="queued_for_download")
        self.refresh_projects()
        self._start_pending_downloads()
        self._update_download_status()

    def _start_pending_downloads(self):
        while (
            self.pending_downloads
            and len(self.active_downloads) < self.MAX_SIMULTANEOUS_DOWNLOADS
        ):
            request = self.pending_downloads.pop(0)
            worker = DownloadWorker(
                request["id"],
                request["url"],
                request["output"],
                request["quality"],
            )
            worker.progress.connect(self._on_download_progress)
            self.worker_refs.add(worker)
            worker.finished.connect(lambda w=worker: self._release_worker(w))
            worker.completed.connect(self._on_download_completed)
            worker.failed.connect(self._on_download_failed)
            worker.cancelled.connect(self._on_download_cancelled)
            self.active_downloads[request["id"]] = {
                "worker": worker,
                "request": request,
            }
            self._write_project_fields(request["project"], status="downloading")
            worker.start()

        self.refresh_projects()
        self._update_download_status()

    def _on_download_progress(self, project_id: str, data: dict):
        active = self.active_downloads.get(project_id)
        if not active:
            return
        name = active["request"]["name"]
        status = data.get("status", "downloading")
        percent = data.get("percent")
        task = self.download_task_widgets.get(project_id)
        if percent is None:
            detail = "estimating progress"
            if task:
                task["bar"].setRange(0, 0)
        else:
            detail = f"{percent:.1f}%"
            if task:
                task["bar"].setRange(0, 100)
                task["bar"].setValue(max(0, min(100, int(percent))))
        if status == "processing":
            detail = "merging / finalizing"
        if task:
            task["label"].setText(f"{name}: {status} ({detail})")
        self.download_status.setText(f"Latest update: {name} — {status}")

    def _finish_worker(self, project_id: str):
        self.active_downloads.pop(project_id, None)
        self._start_pending_downloads()

    def _on_download_completed(self, project_id: str, file_path: str):
        active = self.active_downloads.get(project_id)
        if active:
            self._write_project_fields(
                active["request"]["project"],
                status="downloaded",
                source_file=file_path,
            )
            self._set_download_task_state(project_id, "Completed", 100)
            self.statusBar().showMessage(
                f"Download completed: {Path(file_path).name}", 8000
            )
        self._finish_worker(project_id)
        self.refresh_projects()

    def _on_download_failed(self, project_id: str, error: str):
        active = self.active_downloads.get(project_id)
        if active:
            self._write_project_fields(
                active["request"]["project"],
                status="download_failed",
                download_error=error,
            )
            self._set_download_task_state(project_id, "Failed", 0)
        QMessageBox.warning(
            self, "Download failed",
            f"The download did not complete.\n\n{error}\n\n"
            "Some sites may restrict downloads or require access methods that this application does not bypass."
        )
        self._finish_worker(project_id)
        self.refresh_projects()

    def _on_download_cancelled(self, project_id: str):
        active = self.active_downloads.get(project_id)
        if active:
            self._write_project_fields(
                active["request"]["project"],
                status="download_cancelled",
            )
            self._set_download_task_state(project_id, "Cancelled", 0)
        self._finish_worker(project_id)
        self.refresh_projects()

    def cancel_selected_download(self):
        project = self._selected_project()
        if not project:
            return
        project_id = project["id"]

        for index, request in enumerate(self.pending_downloads):
            if request["id"] == project_id:
                self.pending_downloads.pop(index)
                self._set_download_task_state(project_id, "Cancelled before start", 0)
                self._write_project_fields(request["project"], status="download_cancelled")
                self.refresh_projects()
                self._update_download_status()
                return

        active = self.active_downloads.get(project_id)
        if active:
            active["worker"].cancel()
            self.download_status.setText(
                f"Cancelling download: {active['request']['name']}..."
            )
        else:
            QMessageBox.information(
                self, "No active download",
                "The selected project has no queued or active download."
            )

    def _update_download_status(self):
        active_count = len(self.active_downloads)
        queued_count = len(self.pending_downloads)
        self.download_status.setText(
            f"Downloads active: {active_count} | Waiting: {queued_count} | "
            f"Maximum active: {self.MAX_SIMULTANEOUS_DOWNLOADS}"
        )

    def open_project_details(self, item):
        project = item.data(Qt.ItemDataRole.UserRole)
        QMessageBox.information(
            self, project["name"],
            f"Name: {project['name']}\nURL: {project['source_url']}\n"
            f"Status: {project.get('status', 'created')}\n"
            f"Source file: {project.get('source_file', 'Not downloaded')}\n"
            f"Created: {project.get('created_at', '')}\n"
            f"Folder: {project['directory']}"
        )

    def closeEvent(self, event):
        if self.worker_refs:
            answer = QMessageBox.question(
                self,
                "Downloads are running",
                "Cancel active downloads and close ClipForge AI?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if answer != QMessageBox.StandardButton.Yes:
                event.ignore()
                return
            self.pending_downloads.clear()
            for worker in list(self.worker_refs):
                worker.cancel()
            for worker in list(self.worker_refs):
                worker.wait()
        event.accept()
