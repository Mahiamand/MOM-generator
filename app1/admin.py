#from django.contrib import admin

from django.contrib import admin
from .models import FileSave
# from .transcription import create_pdf_from_json

class MymodelAdmin(admin.ModelAdmin):
    list_display=("file","pdf")
admin.site.register(FileSave,MymodelAdmin)  