import os
import uuid
import shutil
from fastapi import UploadFile

UPLOAD_DIR = "/app/uploads"

class StorageService:
    @staticmethod
    def save_resume(file: UploadFile) -> str:
        if not os.path.exists(UPLOAD_DIR):
            os.makedirs(UPLOAD_DIR)
            
        file_extension = file.filename.split(".")[-1] if file.filename else "pdf"
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        return file_path

    @staticmethod
    def get_resume_path(filename: str) -> str:
        return os.path.join(UPLOAD_DIR, filename)
