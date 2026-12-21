from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

from .models import Document, DocumentChunk, ChatSession, ChatMessage

from .pdf_processor import extract_text_from_pdf
from .text_chunker import split_text_into_chunks

from .rag_service import (
    get_important_clauses,
    ask_question,
    get_document_summary
)

# ---------------- HOME ----------------

@login_required
def home(request):

    documents = Document.objects.filter(
        user=request.user
    ).order_by('-uploaded_at')

    return render(request, 'home.html', {
        'documents': documents
    })


# ---------------- DOCUMENT SUMMARY ----------------

@login_required
def document_summary(request, document_id):

    document = Document.objects.get(
        id=document_id,
        user=request.user
    )

    summary = get_document_summary(document)

    return render(request, 'summary.html', {
        'document': document,
        'summary': summary
    })


# ---------------- IMPORTANT CLAUSES ----------------

@login_required
def important_clauses(request, document_id):

    document = Document.objects.get(
        id=document_id,
        user=request.user
    )

    clauses = get_important_clauses(document)

    return render(request, 'clauses.html', {
        'document': document,
        'clauses': clauses
    })


# ---------------- REGISTER ----------------

def register(request):

    if request.method == 'POST':

        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if User.objects.filter(username=email).exists():

            return render(request, 'register.html', {
                'error': 'Email already registered'
            })

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=name
        )

        login(request, user)

        return redirect('home')

    return render(request, 'register.html')


# ---------------- LOGIN ----------------

def user_login(request):

    if request.method == 'POST':

        email = request.POST.get('email')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=email,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect('home')

        return render(request, 'login.html', {
            'error': 'Invalid email or password'
        })

    return render(request, 'login.html')


# ---------------- LOGOUT ----------------

def user_logout(request):

    logout(request)

    return redirect('login')


# ---------------- UPLOAD DOCUMENT ----------------

@login_required
def upload_document(request):

    if request.method == 'POST':

        title = request.POST.get('title')
        pdf_file = request.FILES.get('pdf_file')

        if not pdf_file or not pdf_file.name.lower().endswith('.pdf'):

            return render(request, 'upload.html', {
                'error': 'Please select a PDF file.'
            })

        # Save uploaded document
        document = Document.objects.create(
            user=request.user,
            title=title or pdf_file.name,
            file=pdf_file
        )

        # Extract PDF text
        pages = extract_text_from_pdf(
            document.file.path
        )

        # Split and save document chunks
        for page in pages:

            chunks = split_text_into_chunks(
                page["text"]
            )

            for index, chunk in enumerate(chunks):

                DocumentChunk.objects.create(
                    document=document,
                    chunk_index=index,
                    text=chunk,
                    page_number=page["page_number"]
                )

        return redirect('home')

    return render(request, 'upload.html')


# ---------------- CHAT ----------------

@login_required
def chat(request):

    # Get or create chat session
    session, created = ChatSession.objects.get_or_create(
        user=request.user,
        title='New Chat'
    )

    # Get logged-in user's documents
    documents = Document.objects.filter(
        user=request.user
    ).order_by('-uploaded_at')

    selected_document = None
    error = None

    # Get selected document ID
    document_id = (
        request.POST.get('document_id')
        or request.GET.get('document_id')
    )

    # Find selected document
    if document_id:

        try:

            selected_document = documents.get(
                id=document_id
            )

        except (Document.DoesNotExist, ValueError):

            error = "Please select a valid document."

    # Handle question submission
    if request.method == 'POST':

        question = request.POST.get(
            'question', ''
        ).strip()

        if not selected_document:

            error = "Please select a document before asking a question."

        elif question:

            # Save user question
            ChatMessage.objects.create(
                session=session,
                role='user',
                content=question
            )

            try:

                # Generate answer using selected document
                answer = ask_question(
                    question,
                    selected_document
                )

            except Exception as e:

                print("Chat error:", e)

                answer = (
                    "Sorry, an error occurred while generating "
                    "the answer. Please try again."
                )

            # Save AI answer
            ChatMessage.objects.create(
                session=session,
                role='assistant',
                content=answer
            )

    # Retrieve chat history
    messages = ChatMessage.objects.filter(
        session=session
    ).order_by('created_at')

    return render(request, 'chat.html', {
        'messages': messages,
        'session': session,
        'documents': documents,
        'selected_document': selected_document,
        'error': error
    })
