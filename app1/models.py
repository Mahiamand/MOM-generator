from django.db import models
from django.contrib.auth.models import User

class FileSave(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)  # Add this line
    file = models.FileField(upload_to='uploads/')
    pdf = models.FileField(upload_to='pdfs/')
    transcription = models.FileField(upload_to='transcriptions/')  
    created_at = models.DateTimeField(auto_now_add=True)


