import tomllib
from pathlib import Path

CONFIG = Path(__file__).resolve().parents[1] / "streamlit_app" / ".streamlit" / "config.toml"


def _load():
    return tomllib.loads(CONFIG.read_text(encoding="utf-8"))


def test_config_is_valid_toml_and_keeps_existing_settings():
    data = _load()
    assert data["server"]["maxUploadSize"] == 25
    assert data["browser"]["gatherUsageStats"] is False


def test_theme_defines_the_brand_colours():
    theme = _load()["theme"]
    for key in ("primaryColor", "backgroundColor", "secondaryBackgroundColor", "textColor"):
        assert theme[key].startswith("#") and len(theme[key]) == 7
    assert theme["base"] == "light"
