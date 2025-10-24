from django.core.exceptions import ValidationError
import os

def validate_file_extension(value):
    ext = os.path.splitext(value.name)[1].lower()
    valid_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.svg', '.mp4', '.webm', '.ogg', '.pdf', '.doc', '.docx', '.ppt', '.pptx', '.txt', '.mp3', '.wav', '.zip', '.rar']
    if not ext in valid_extensions:
        raise ValidationError('File type not supported.')

def validate_file_size(value):
    filesize = value.size
    if filesize > 10485760: # 10MB
        raise ValidationError("The maximum file size that can be uploaded is 10MB")