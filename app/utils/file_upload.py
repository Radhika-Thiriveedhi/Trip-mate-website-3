import os
import uuid
from werkzeug.utils import secure_filename
from flask import current_app

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'gif'}
ALLOWED_SUBFOLDERS = {'profiles', 'properties', 'packages'}


def allowed_file(filename):
    """Return True if filename has an allowed image extension."""
    return bool(filename) and '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_uploaded_file(file, subfolder='profiles'):
    """
    Saves an uploaded file safely and returns the relative path from static/
    """
    if not file or file.filename == '':
        return None

    if not allowed_file(file.filename):
        return None

    if subfolder not in ALLOWED_SUBFOLDERS:
        subfolder = 'profiles'

    filename = secure_filename(file.filename)
    unique_name = f"{uuid.uuid4().hex[:12]}_{filename}"
    
    target_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], subfolder)
    os.makedirs(target_dir, exist_ok=True)
    
    file_path = os.path.join(target_dir, unique_name)
    file.save(file_path)
    
    return f"uploads/{subfolder}/{unique_name}"
