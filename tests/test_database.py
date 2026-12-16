
from unittest.mock import MagicMock

from app.database import get_db, SessionLocal


def test_get_db_returns_session(monkeypatch):
    mock_session = MagicMock()

    monkeypatch.setattr(
        "app.database.SessionLocal",
        lambda: mock_session
    )

    generator = get_db()
    session = next(generator)

    assert session is mock_session

    generator.close()

    mock_session.close.assert_called_once()


def test_get_db_closes_session_after_exception(monkeypatch):
    mock_session = MagicMock()

    monkeypatch.setattr(
        "app.database.SessionLocal",
        lambda: mock_session
    )

    generator = get_db()
    session = next(generator)

    assert session is mock_session

    try:
        generator.throw(RuntimeError("Error simulado"))
    except RuntimeError:
        pass

    mock_session.close.assert_called_once()
