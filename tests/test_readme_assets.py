import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_every_screenshot_in_the_readme_exists():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    for name in re.findall(r"\(assets/screenshots/([^)]+\.png)\)", text):
        assert (ROOT / "assets" / "screenshots" / name).exists(), name


def test_the_readme_has_the_tour_section():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "## Tour of the app" in text
    for view in ("Chat", "Data", "Explore", "Dashboard"):
        assert f"| {view} |" in text
