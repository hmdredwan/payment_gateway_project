from celery import shared_task
from django.contrib.auth.models import User
from .models import FileUpload, ActivityLog
from docx import Document
import os

@shared_task
def process_file_word_count(file_upload_id):
    try:
        file_upload = FileUpload.objects.get(id=file_upload_id)
        file_path = file_upload.file.path
        word_count = 0

        if file_path.endswith('.txt'):
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                word_count = len(content.split())
        elif file_path.endswith('.docx'):
            doc = Document(file_path)
            word_count = sum(len(p.text.split()) for p in doc.paragraphs)

        file_upload.word_count = word_count
        file_upload.status = 'completed'
        file_upload.save()

        ActivityLog.objects.create(
            user=file_upload.user,
            action='file_processed',
            metadata={'file_id': file_upload_id, 'word_count': word_count}
        )
    except Exception as e:
        file_upload.status = 'failed'
        file_upload.save()
        ActivityLog.objects.create(
            user=file_upload.user,
            action='file_process_failed',
            metadata={'file_id': file_upload_id, 'error': str(e)}
        )