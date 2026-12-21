
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('upload/', views.upload_document, name='upload'),
    path('chat/', views.chat, name='chat'),
    path(
    'summary/<int:document_id>/',
    views.document_summary,
    name='document_summary'
),
path(
    'clauses/<int:document_id>/',
    views.important_clauses,
    name='important_clauses'
),
]
