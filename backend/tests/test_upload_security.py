import pytest
from fastapi import HTTPException
from unittest.mock import MagicMock, AsyncMock

from routers.upload import serve_upload
from models.student import Student

# Dummy student
dummy_student = Student(id=123, email="test@student.com", name="Test Student")

@pytest.mark.asyncio
async def test_serve_upload_path_traversal():
    """
    Tests that serve_upload rejects filenames containing path traversal patterns (e.g. .., /, \\).
    """
    mock_db = MagicMock()
    mock_db.execute = AsyncMock()
    
    # Mock db.execute to return a synchronous result mock
    mock_result = MagicMock()
    mock_session = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_session
    mock_db.execute.return_value = mock_result
    
    # 1. Test containing double-dot traversal
    with pytest.raises(HTTPException) as exc_info:
        await serve_upload(session_id=1, filename="../../secret.txt", current_student=dummy_student, db=mock_db)
    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == "Invalid filename"

    # 2. Test containing slashes
    with pytest.raises(HTTPException) as exc_info:
        await serve_upload(session_id=1, filename="subfolder/file.jpg", current_student=dummy_student, db=mock_db)
    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == "Invalid filename"

@pytest.mark.asyncio
async def test_serve_upload_idor():
    """
    Tests that serve_upload prevents IDOR by confirming that the session belongs to the logged-in student.
    """
    mock_db = MagicMock()
    mock_db.execute = AsyncMock()
    
    # Mock db.execute to return a synchronous result mock that returns None (not found)
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = None
    mock_db.execute.return_value = mock_result
    
    with pytest.raises(HTTPException) as exc_info:
        await serve_upload(session_id=999, filename="image.jpg", current_student=dummy_student, db=mock_db)
    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == "Session not found"
