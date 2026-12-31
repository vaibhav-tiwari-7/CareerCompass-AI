import pytest
from pathlib import Path
from core import db

@pytest.fixture
def isolated_db(tmp_path,monkeypatch):
    monkeypatch.setattr(db,"DB",str(tmp_path/"test.db"))
    db.init_db()
    return db
