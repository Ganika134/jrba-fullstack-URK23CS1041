# Step 1 – Configure Isolated Flask Test Database

import os
import tempfile

TEST_DIRECTORY = tempfile.mkdtemp(prefix="aadukalam_tests_")
TEST_DATABASE = os.path.join(TEST_DIRECTORY, "test_arena.db")

os.environ["DATABASE_PATH"] = TEST_DATABASE
os.environ["APP_ENV"] = "testing"
os.environ["SECRET_KEY"] = "test-secret-key"

import pytest
import app as application


@pytest.fixture
def client():
    if os.path.exists(TEST_DATABASE):
        os.remove(TEST_DATABASE)

    application.init_db()

    application.app.config["TESTING"] = True

    with application.app.test_client() as test_client:
        yield test_client
