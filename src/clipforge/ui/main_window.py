from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QListWidget, QListWidgetItem, QFileDialog, QMessageBox,
    QGroupBox, QFormLayout, QStatusBar,
)
from clipforge.core.settings import AppSettings
from clipforge.core.project_store import ProjectStore
from clipforge.core.url_validation import validate_video_url


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = AppSettings()
        self.store = ProjectStore(self.settings.projects_directory)
        self.setWindowTitle("ClipForge AI")
        self.resize(1050, 700)
        self.setMinimumSize(800, 550)
        self._build_ui()
        self.refresh_projects()

    def _build_ui(self):
        central = QWidget()
        layout = QVBoxLayout(central)

        title = QLabel("ClipForge AI")
        title.setStyleSheet("font-size: 28px; font-weight: bold; padding: 12px;")
        layout.addWidget(title)
        intro = QLabel("Create projects for AI-assisted short-form video editing.")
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
        refresh = QPushButton("Refresh projects")
        refresh.clicked.connect(self.refresh_projects)
        projects_layout.addWidget(refresh)
        layout.addWidget(projects_group, 1)

        engines = QGroupBox("Processing engines")
        engine_row = QHBoxLayout(engines)
        for text in (
            "Downloader: not connected",
            "TinyASR: not connected",
            "Qwen: not connected",
            "FFmpeg: not connected",
        ):
            label = QLabel(text)
            label.setStyleSheet("color: #b07820;")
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
        self.url_input.clear()
        self.name_input.clear()
        self.statusBar().showMessage(f"Created: {project.name}", 5000)
        QMessageBox.information(
            self, "Project created",
            f"Project: {project.name}\nPlatform: {platform}\nFolder: {project.directory}\n\n"
            "This MVP creates and saves projects. Downloading and AI analysis are not connected yet."
        )

    def choose_projects_folder(self):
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
        self.projects_list.clear()
        for project in self.store.list_projects():
            item = QListWidgetItem(f"{project['name']} | {project.get('status', 'created')}")
            item.setData(Qt.ItemDataRole.UserRole, project)
            self.projects_list.addItem(item)

    def open_project_details(self, item):
        project = item.data(Qt.ItemDataRole.UserRole)
        QMessageBox.information(
            self, project["name"],
            f"Name: {project['name']}\nURL: {project['source_url']}\n"
            f"Created: {project.get('created_at', '')}\nFolder: {project['directory']}"
        )
