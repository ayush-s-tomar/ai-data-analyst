import py_compile
from pathlib import Path

APP = Path(__file__).resolve().parents[1] / "streamlit_app"


def test_ui_modules_compile():
    for name in (
        "streamlit_app.py",
        "landing.py",
        "workspace.py",
        "ui_helpers.py",
        "explorer_view.py",
        "cleaning_view.py",
        "dashboard_view.py",
        "explore.py",
        "cleaning.py",
        "dashboard.py",
        "export.py",
        "errors.py",
        "followups.py",
    ):
        py_compile.compile(str(APP / name), doraise=True)


def test_the_complexity_exemption_is_gone():
    assert "noqa: C901" not in (APP / "streamlit_app.py").read_text(encoding="utf-8")
