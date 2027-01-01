from clipforge.core.project_store import ProjectStore


def test_create_project(tmp_path):
    store = ProjectStore(tmp_path)
    project = store.create_project("Test Project", "https://youtu.be/test")
    folder = tmp_path / f"Test Project_{project.id[:8]}"
    assert (folder / "source").exists()
    assert (folder / "transcripts").exists()
    assert (folder / "clips").exists()
    assert (folder / "exports").exists()
    assert (folder / "project.json").exists()


def test_load_project(tmp_path):
    store = ProjectStore(tmp_path)
    project = store.create_project("Loading Test", "https://youtu.be/example")
    data = store.load_project(project.directory)
    assert data["name"] == "Loading Test"
    assert data["source_url"] == "https://youtu.be/example"


def test_list_projects(tmp_path):
    store = ProjectStore(tmp_path)
    store.create_project("One", "https://youtu.be/one")
    store.create_project("Two", "https://youtu.be/two")
    assert len(store.list_projects()) == 2
