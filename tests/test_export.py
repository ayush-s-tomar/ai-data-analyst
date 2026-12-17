import io

import pandas as pd

from export import export_name, to_csv_bytes, to_excel_bytes


def test_export_name_is_safe_and_readable():
    assert export_name("My Sales (2024).xlsx", "data") == "My-Sales-2024-data"
    assert export_name("../../etc/passwd", "data") == "passwd-data"
    assert export_name("", "x") == "data-x"
    assert export_name(None, "x") == "data-x"


def test_csv_has_a_bom_and_round_trips_text():
    raw = to_csv_bytes(pd.DataFrame({"name": ["Jos\u00e9"], "n": [1]}))
    assert raw.startswith(b"\xef\xbb\xbf")
    back = pd.read_csv(io.BytesIO(raw), encoding="utf-8-sig")
    assert back.loc[0, "name"] == "Jos\u00e9"


def test_excel_round_trips_values():
    frame = pd.DataFrame({"a": [1, 2], "b": ["x", "y"]})
    back = pd.read_excel(io.BytesIO(to_excel_bytes(frame)))
    assert back["a"].tolist() == [1, 2] and back["b"].tolist() == ["x", "y"]


def test_excel_survives_cells_it_cannot_store():
    raw = to_excel_bytes(pd.DataFrame({"x": [[1, 2], [3]]}))
    assert len(pd.read_excel(io.BytesIO(raw))) == 2
