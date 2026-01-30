# students/urls.py
from django.urls import path
from . import views

app_name = 'students'

urlpatterns = [
	# Index/Dashboard
	path('', views.index, name='index'),
	path('dashboard/', views.dashboard, name='dashboard'),

	# Student self submission with preview
	path('submit/', views.student_submit, name='student_submit'),
	path("profile/", views.my_profile, name="my_profile"),
    path("profile/edit/", views.edit_profile, name="edit_profile"),
	# Students list/detail
	path('students/', views.student_list, name='student_list'),
	path('student/<int:pk>/', views.student_detail, name='student_detail'),
	path('student/<int:pk>/pdf/', views.student_pdf, name='student_pdf'),

	# Admin CRUD
	path('student/add/', views.student_create, name='student_create'),
	path('student/<int:pk>/edit/', views.student_edit, name='student_edit'),
	path('student/<int:pk>/delete/', views.student_delete, name='student_delete'),

	# Excel upload
	path('upload/', views.upload_excel, name='upload_excel'),

	# Schools management
	path('schools/', views.school_list, name='school_list'),
	path('school/add/', views.school_create, name='school_create'),
	path('school/<int:pk>/edit/', views.school_edit, name='school_edit'),
	path('school/<int:pk>/delete/', views.school_delete, name='school_delete'),

	# ID Cards
	path('generate/<int:student_id>/', views.generate_card, name='generate_card'),
	path('generate_batch/', views.generate_cards_batch, name='generate_cards_batch'),
	path('send_email/', views.send_idcards_email, name='send_idcards_email'),
	path('log/<int:log_id>/printed/', views.mark_printed, name='mark_printed'),

	# Courses
	path('courses/', views.course_list, name='course_list'),
	# Admin course CRUD (must be before slug route)
	path('courses/add/', views.course_create, name='course_add'),
	path('courses/<slug:slug>/edit/', views.course_edit, name='course_edit'),
	path('courses/<slug:slug>/delete/', views.course_delete, name='course_delete'),
	# Course detail (keep last)
	path('courses/<slug:slug>/', views.course_detail, name='course_detail'),

	# Gallery
	path('gallery/', views.gallery_list, name='gallery_list'),
	# Admin gallery CRUD (must be before slug route)
	path('gallery/add/', views.gallery_add, name='gallery_add'),
	path('gallery/<slug:slug>/edit/', views.gallery_edit, name='gallery_edit'),
	path('gallery/<slug:slug>/delete/', views.gallery_delete, name='gallery_delete'),
	# Gallery detail (keep last)
	path('gallery/<slug:slug>/', views.gallery_detail, name='gallery_detail'),
]