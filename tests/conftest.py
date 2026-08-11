# -*- coding: utf-8 -*-
"""Fixture dùng chung cho test: thay MongoDB thật bằng mongomock."""

import mongomock
import pytest

from database import db_manager


@pytest.fixture
def mongomock_db(monkeypatch):
    """Thay database thật của db_manager bằng một database mongomock trống."""
    client = mongomock.MongoClient()
    db = client["QuanLySinhVien_test"]
    monkeypatch.setattr(db_manager, "_db", db)
    db_manager.init_db()
    return db
