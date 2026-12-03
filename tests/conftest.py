import os
import sys
import pytest

# Ensure root workspace directory is in sys.path for test discovery
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)


@pytest.fixture
def client(app):
    """Shared Flask test client fixture."""
    return app.test_client()
