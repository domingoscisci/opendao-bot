import uuid
import tempfile


def get_file_path(suffix: str) -> str:
    uid = uuid.uuid4().hex
    path = tempfile.mkstemp(suffix=suffix, prefix=uid)[1]
    print(f"✅ Temporary file created at: {path}")
    return path
