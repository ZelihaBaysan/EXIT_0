"""Run tests against a fresh story database, including when a single test is selected."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest


def pytest_configure(config):
    directory = TemporaryDirectory(prefix="exit0-tests-")
    config.add_cleanup(directory.cleanup)
    env = pytest.MonkeyPatch()
    env.setenv("DATABASE_URL", "sqlite:///" + (Path(directory.name) / "test.db").as_posix())
    config.add_cleanup(env.undo)

    from app.database import engine
    from seed_database import seed_all

    config.add_cleanup(engine.dispose)
    seed_all()
