import hashlib
import os
import shutil
import tempfile
import uuid
import zipfile
from pathlib import Path
from typing import Iterable, Tuple

import aiofiles
from fastapi import UploadFile

from ..core.config import get_settings

settings = get_settings()


def sanitize_filename(filename: str) -> str:
    keepcharacters = (" ", ".", "_", "-")
    sanitized = "".join(c for c in filename if c.isalnum() or c in keepcharacters).strip()
    return sanitized or "file"


def build_material_path(course_id: int, week_no: int, filename: str) -> Path:
    safe_name = sanitize_filename(filename)
    return (
        settings.file_storage_root
        / str(course_id)
        / f"week-{week_no}"
        / "materials"
        / safe_name
    )


def build_submission_base_path(
    course_id: int,
    week_no: int,
    assignment_id: int,
    student_id: int,
    submission_id: int,
) -> Path:
    return (
        settings.file_storage_root
        / str(course_id)
        / f"week-{week_no}"
        / f"assignment-{assignment_id}"
        / f"student-{student_id}"
        / f"submission-{submission_id}"
    )


async def save_upload_file(file: UploadFile, destination: Path) -> tuple[int, str | None]:
    destination.parent.mkdir(parents=True, exist_ok=True)
    hasher = hashlib.sha256()
    total_bytes = 0

    temp_fd, temp_path = tempfile.mkstemp(
        dir=settings.temp_storage_root, prefix="upload-", suffix=".tmp"
    )
    os.close(temp_fd)

    try:
        async with aiofiles.open(temp_path, "wb") as out_file:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                total_bytes += len(chunk)
                hasher.update(chunk)
                await out_file.write(chunk)

        shutil.move(temp_path, destination)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    checksum = hasher.hexdigest()
    return total_bytes, checksum


def zip_named_files(files: Iterable[Tuple[Path, str]], output_zip: Path | None = None) -> Path:
    if output_zip is None:
        output_zip = settings.temp_storage_root / f"batch-{uuid.uuid4().hex}.zip"
    output_zip.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(output_zip, mode="w", compression=zipfile.ZIP_DEFLATED) as zipf:
        for file_path, arcname in files:
            if not file_path.exists():
                continue
            zipf.write(file_path, arcname)

    return output_zip


def delete_submission_files(submission) -> None:
    """
    Delete all files associated with a submission.
    """
    from ..models.submission import SubmissionFile

    # Get the submission directory path
    if submission.files:
        # Use the first file to determine the submission directory
        first_file = submission.files[0]
        file_path = Path(settings.file_storage_root) / first_file.file_path
        submission_dir = file_path.parent

        # Delete the entire submission directory
        if submission_dir.exists() and submission_dir.is_dir():
            shutil.rmtree(submission_dir)

    # Also delete individual files from database
    for submission_file in submission.files:
        file_path = Path(settings.file_storage_root) / submission_file.file_path
        if file_path.exists():
            file_path.unlink(missing_ok=True)

