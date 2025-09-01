from django.shortcuts import render, HttpResponse, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from .forms import UploadFileForm
from django.conf import settings
import os
from .models import FileSave
from django.views.decorators.csrf import csrf_exempt
from .utils import handle_uploaded_file
from .transcription import transcribe
import os
# settings.py
from django.conf import settings

transcription_path = os.path.join(settings.MEDIA_ROOT, 'transcriptions', 'meeting_summary_2024-06-04_19-15-30.txt')
print(f"Transcription path: {transcription_path}")
def SignupPage(request):
    if request.method == 'POST':
        uname = request.POST.get('username')
        email = request.POST.get('email')
        pass1 = request.POST.get('password1')
        pass2 = request.POST.get('password2')

        if pass1 != pass2:
            return HttpResponse("Your password and confirm password are not the same!")
        else:
            my_user = User.objects.create_user(uname, email, pass1)
            my_user.save()
            return redirect('login')

    return render(request, 'signup.html')

@csrf_exempt
def LoginPage(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        pass1 = request.POST.get('pass')
        user = authenticate(request, username=username, password=pass1)
        if user is not None:
            login(request, user)
            return redirect("/fileupload/")
        else:
            return HttpResponse("Username or Password is incorrect!")

    return render(request, 'login.html')


@login_required
def upload_file(request):
    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            file_path = handle_uploaded_file(request.FILES['file'])
            print(file_path)
            docx_path, transcription_text = transcribe(file_path)
            
            # Generate the text file from transcription_text
            text_file_name = os.path.splitext(os.path.basename(docx_path))[0] + '.txt'
            print(text_file_name)
            text_file_path = os.path.join(settings.MEDIA_ROOT, 'transcriptions', text_file_name)
            print(text_file_path)
            
            # Ensure the directory exists
            os.makedirs(os.path.dirname(text_file_path), exist_ok=True)
            
            # Write the transcription text to the text file
            with open(text_file_path, 'w', encoding='utf-8') as text_file:
                text_file.write(transcription_text)
            relative_file_path = os.path.relpath(file_path, settings.MEDIA_ROOT)
            relative_docx_path = os.path.relpath(docx_path, settings.MEDIA_ROOT)
            relative_text_path = os.path.relpath(text_file_path, settings.MEDIA_ROOT)
            user_profile = FileSave.objects.create(
                user=request.user,  
                file=relative_file_path,
                pdf=relative_docx_path,
                transcription=relative_text_path
            )
            user_profile.save()
            
            # Provide the download link for the text file
            text_file_url = os.path.join(settings.MEDIA_URL, 'transcriptions', text_file_name)
            print(text_file_url)
            
            return render(request, 'Fileupload.html', {'pdf_url': os.path.basename(docx_path), 'text_file_url': os.path.basename(text_file_url)})
    else:
        form = UploadFileForm()
    
    return render(request, 'Fileupload.html', {'form': form})

def download_docx(request, doc_filename):
    doc_file_path = os.path.join(settings.MEDIA_ROOT, 'pdfs', doc_filename)
    print(doc_file_path)
    if os.path.exists(doc_file_path):
        with open(doc_file_path, 'rb') as doc_file:
            response = HttpResponse(doc_file.read(), content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            response['Content-Disposition'] = 'attachment; filename=' + doc_filename
            return response
    else:
        return HttpResponse("The requested DOCX file does not exist.", status=404)
@login_required
def dashboard(request):
    user_files = FileSave.objects.filter(user=request.user)
    context = {'user_files': user_files}
    return render(request, 'dashboard.html', context)

#code for the transcription to be text with text file for the transcription
def download_txt(request, doc_filename):
    doc_file_path = os.path.join(settings.MEDIA_ROOT, 'transcriptions', doc_filename)
    relative_text_path = os.path.relpath(doc_file_path, settings.MEDIA_ROOT)
    print("rel",relative_text_path)
    print("doc",doc_file_path)
    if os.path.exists(doc_file_path):
        with open(doc_file_path, 'rb') as doc_file:
            response = HttpResponse(doc_file.read(), content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            response['Content-Disposition'] = 'attachment; filename=' + doc_filename
            return response
    else:
        return HttpResponse("The requested DOCX file does not exist.", status=404)






