import pytest

import db


@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    """Use a fresh temporary database for every test."""
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.init_db()