from datetime import datetime
import os
import threading
import logging

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import EmailMessage
from django.core.paginator import Paginator
from django.db import transaction, models
from django.db.models import Q
from django.db.models.functions import TruncMonth
from django.http import FileResponse, Http404, HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ExcelUploadForm, SchoolForm, StudentForm, StudentSubmitForm, CourseForm, CourseImageFormSet, GalleryAlbumForm, GalleryImageFormSet
from .models import IDCardGenerationLog, School, Student, Course, GalleryAlbum
from .utils import generate_id_card_pdf
from django.core.files.base import ContentFile
from django.db import IntegrityError
import requests


logger = logging.getLogger(__name__)


def _send_idcard_email_background(student_obj, log_obj):
	try:
		if not (student_obj and student_obj.email and log_obj and log_obj.pdf_file):
			return
		# Ensure file is opened fresh in this thread
		log_obj.pdf_file.open('rb')
		pdf_bytes = log_obj.pdf_file.read()
		log_obj.pdf_file.close()
		email = EmailMessage(
			subject="Your Student ID Card",
			body=f"Dear {student_obj.name},\n\nPlease find attached your student ID card.\n\nRegards,\nSchool",
			from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@example.com'),
			to=[student_obj.email],
		)
		email.attach(os.path.basename(log_obj.pdf_file.name), pdf_bytes, 'application/pdf')
		email.send(fail_silently=False)
		log_obj.sent_email = True
		log_obj.save(update_fields=['sent_email'])
	except Exception as exc:
		# Log the exception for debugging
		logger.exception("Failed to send ID card email: %s", exc)
		# Do not raise; keep background thread silent for user
		pass


def user_is_admin(user):
	return user.is_authenticated and (getattr(user, 'is_superadmin', False) or getattr(user, 'is_school_admin', False) or getattr(user, 'is_staff_member', False))


# Public index page - no login required
def index(request):
	# Handle form submission
	if request.method == 'POST':
		form = StudentSubmitForm(request.POST, request.FILES)
		if form.is_valid():
			student = form.save(commit=False)
			student.is_approved = False  # Requires admin approval
			student.save()
			messages.success(request, "Student details submitted successfully! Your information will be reviewed by administrators.")
			return redirect('students:index')
		else:
			# If form is invalid, show errors
			messages.error(request, "Please correct the errors below.")
	else:
		form = StudentSubmitForm()
	
	# Get school information and featured entities for public display
	schools = School.objects.all()
	courses = Course.objects.filter(is_active=True)[:6]
	albums = GalleryAlbum.objects.filter(is_active=True)[:6]
	
	return render(request, 'students/index.html', {
		'schools': schools,
		'form': form,
		'courses': courses,
		'albums': albums,
	})


# @login_required
# def dashboard(request):
# 	if user_is_admin(request.user):
# 		students_qs = Student.objects.all()
# 	else:
# 		students_qs = Student.objects.filter(is_approved=True)

# 	total_students = students_qs.count()
# 	total_approved = students_qs.filter(is_approved=True).count()
# 	total_cards_generated = Student.objects.filter(card_generated=True).count()
# 	total_cards_emailed = IDCardGenerationLog.objects.filter(sent_email=True).count()
# 	total_cards_printed = IDCardGenerationLog.objects.filter(printed=True).count()

# 	by_class = list(students_qs.values('class_name').order_by('class_name').annotate(c=models.Count('id')))
# 	by_section = list(students_qs.values('section').order_by('section').annotate(c=models.Count('id')))
# 	monthly_regs = list(
# 		students_qs.annotate(m=TruncMonth('created_at'))
# 		.values('m').order_by('m').annotate(c=models.Count('id'))
# 	)
# 	gen_vs_email = list(
# 		IDCardGenerationLog.objects.annotate(m=TruncMonth('created_at'))
# 		.values('m').order_by('m')
# 		.annotate(g=models.Count('id'), e=models.Count('id', filter=Q(sent_email=True)))
# 	)

# 	recent_students = students_qs.order_by('-created_at')[:10]

# 	return render(request, 'students/dashboard.html', {
# 		'total_students': total_students,
# 		'total_approved': total_approved,
# 		'total_cards_generated': total_cards_generated,
# 		'total_cards_emailed': total_cards_emailed,
# 		'total_cards_printed': total_cards_printed,
# 		'by_class': by_class,
# 		'by_section': by_section,
# 		'monthly_regs': monthly_regs,
# 		'gen_vs_email': gen_vs_email,
# 		'recent_students': recent_students,
# 	})


from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import StudentProfileForm
from .models import Student


@login_required
def my_profile(request):
    # make sure each user has a student profile
    student, created = Student.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = StudentProfileForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect("my_profile")
    else:
        form = StudentProfileForm(instance=student)

    return render(request, "students/profile.html", {"form": form, "student": student})


@login_required
def edit_profile(request):
    # editing is basically same as my_profile
    student, created = Student.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = StudentProfileForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect("my_profile")

    else:
        form = StudentProfileForm(instance=student)

    return render(request, "students/edit_profile.html", {"form": form})

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Count, Q
from django.db.models.functions import TruncMonth
from students.models import Student, IDCardGenerationLog, Course

@login_required
def dashboard(request):
    user = request.user
    
    # If student, show student dashboard
    if hasattr(user, 'student_profile') and user.is_student:
        student = user.student_profile
        
        # Courses enrolled (assuming you have a model like Enrollment)
        enrolled_courses = Course.objects.filter(enrollments__student=student)
        total_enrolled_courses = enrolled_courses.count()

        # Example indicators
        total_courses = Course.objects.count()
        progress_percentage = (total_enrolled_courses / total_courses * 100) if total_courses else 0

        # You can also add charts data here
        monthly_course_enrollments = (
            enrolled_courses.annotate(month=TruncMonth('created_at'))
            .values('month')
            .annotate(count=Count('id'))
            .order_by('month')
        )

        return render(request, 'students/student_dashboard.html', {
            'student': student,
            'enrolled_courses': enrolled_courses,
            'total_enrolled_courses': total_enrolled_courses,
            'progress_percentage': progress_percentage,
            'monthly_course_enrollments': monthly_course_enrollments,
        })

    # If admin/staff, show full dashboard
    elif user_is_admin(user):
        students_qs = Student.objects.all()
        total_students = students_qs.count()
        total_approved = students_qs.filter(is_approved=True).count()
        total_cards_generated = Student.objects.filter(card_generated=True).count()
        total_cards_emailed = IDCardGenerationLog.objects.filter(sent_email=True).count()
        total_cards_printed = IDCardGenerationLog.objects.filter(printed=True).count()

        by_class = list(students_qs.values('class_name').order_by('class_name').annotate(c=Count('id')))
        by_section = list(students_qs.values('section').order_by('section').annotate(c=Count('id')))
        monthly_regs = list(
            students_qs.annotate(m=TruncMonth('created_at'))
            .values('m').order_by('m').annotate(c=Count('id'))
        )
        gen_vs_email = list(
            IDCardGenerationLog.objects.annotate(m=TruncMonth('created_at'))
            .values('m').order_by('m')
            .annotate(g=Count('id'), e=Count('id', filter=Q(sent_email=True)))
        )

        recent_students = students_qs.order_by('-created_at')[:10]

        return render(request, 'students/dashboard.html', {
            'total_students': total_students,
            'total_approved': total_approved,
            'total_cards_generated': total_cards_generated,
            'total_cards_emailed': total_cards_emailed,
            'total_cards_printed': total_cards_printed,
            'by_class': by_class,
            'by_section': by_section,
            'monthly_regs': monthly_regs,
            'gen_vs_email': gen_vs_email,
            'recent_students': recent_students,
        })

    else:
        return render(request, 'students/no_access.html')  # Optional: access denied page


# ---------- Student self submission with preview ----------
def student_submit(request):
	if user_is_admin(request.user):
		return HttpResponseForbidden("Admins should use the admin create form.")
	
	if request.method == 'POST':
		form = StudentSubmitForm(request.POST, request.FILES)
		if form.is_valid():
			student = form.save(commit=False)
			student.is_approved = False
			if request.user.is_authenticated:
				student.created_by = request.user
			try:
				student.save()
			except IntegrityError as ie:
				# Likely unique constraint (roll_no, class_name, section)
				msg = "A student with this roll, program and year already exists."
				if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
					return JsonResponse({'success': False, 'error': msg}, status=400)
				messages.error(request, msg)
				return redirect('students:index')
			
			# Check if request wants JSON response (AJAX request)
			if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
				return JsonResponse({'success': True, 'redirect': True, 'url': str(request.build_absolute_uri('/'))})
			else:
				messages.success(request, "Your details have been submitted for approval.")
				return redirect('students:index')
		else:
			# Check if request wants JSON response (AJAX request)
			if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
				return JsonResponse({'success': False, 'error': 'Please correct the form errors.', 'errors': form.errors}, status=400)
			else:
				messages.error(request, "Please correct the errors below.")
	else:
		form = StudentSubmitForm()
	
	return render(request, 'students/student_registration.html', {'form': form})


# ---------- Courses / Reviews / Gallery ----------
def course_list(request):
	qs = Course.objects.filter(is_active=True).order_by('start_date', 'title')
	per_page = request.GET.get('per_page') or '10'
	if per_page not in ['10','20','30','50']:
		per_page = '10'
	paginator = Paginator(qs, int(per_page))
	page_number = request.GET.get('page')
	page_obj = paginator.get_page(page_number)
	start_index = (page_obj.number - 1) * int(per_page)
	return render(request, 'students/course_list.html', {
		'page_obj': page_obj,
		'per_page': per_page,
		'start_index': start_index,
		'is_admin': user_is_admin(request.user),
	})


def course_detail(request, slug):
	course = get_object_or_404(Course, slug=slug, is_active=True)
	return render(request, 'students/course_detail.html', { 'course': course })


@login_required
def course_create(request):
	if not user_is_admin(request.user):
		return HttpResponseForbidden()
	if request.method == 'POST':
		form = CourseForm(request.POST, request.FILES)
		formset = CourseImageFormSet(request.POST, request.FILES)
		if form.is_valid() and formset.is_valid():
			course = form.save()
			formset.instance = course
			formset.save()
			messages.success(request, 'Course created.')
			return redirect('students:course_detail', slug=course.slug)
	else:
		form = CourseForm()
		formset = CourseImageFormSet()
	return render(request, 'students/course_form.html', { 'form': form, 'formset': formset, 'title': 'Add Course' })


@login_required
def course_edit(request, slug):
	if not user_is_admin(request.user):
		return HttpResponseForbidden()
	course = get_object_or_404(Course, slug=slug)
	if request.method == 'POST':
		form = CourseForm(request.POST, request.FILES, instance=course)
		formset = CourseImageFormSet(request.POST, request.FILES, instance=course)
		if form.is_valid() and formset.is_valid():
			form.save()
			formset.save()
			messages.success(request, 'Course updated.')
			return redirect('students:course_detail', slug=course.slug)
	else:
		form = CourseForm(instance=course)
		formset = CourseImageFormSet(instance=course)
	return render(request, 'students/course_form.html', { 'form': form, 'formset': formset, 'title': 'Edit Course' })


@login_required
def course_delete(request, slug):
	if not user_is_admin(request.user):
		return HttpResponseForbidden()
	course = get_object_or_404(Course, slug=slug)
	if request.method == 'POST':
		course.delete()
		messages.success(request, 'Course deleted.')
		return redirect('students:course_list')
	return render(request, 'students/confirm_delete.html', { 'object': course })


def gallery_list(request):
	albums = GalleryAlbum.objects.filter(is_active=True)
	return render(request, 'students/gallery_list.html', { 'albums': albums })


def gallery_detail(request, slug):
	album = get_object_or_404(GalleryAlbum, slug=slug, is_active=True)
	return render(request, 'students/gallery_detail.html', { 'album': album })


@login_required
def gallery_add(request):
	if not user_is_admin(request.user):
		return HttpResponseForbidden()
	if request.method == 'POST':
		form = GalleryAlbumForm(request.POST, request.FILES)
		formset = GalleryImageFormSet(request.POST, request.FILES)
		if form.is_valid() and formset.is_valid():
			album = form.save()
			formset.instance = album
			formset.save()
			messages.success(request, 'Album created.')
			return redirect('students:gallery_detail', slug=album.slug)
	else:
		form = GalleryAlbumForm()
		formset = GalleryImageFormSet()
	return render(request, 'students/gallery_form.html', { 'form': form, 'formset': formset, 'title': 'Add Album' })


@login_required
def gallery_edit(request, slug):
	if not user_is_admin(request.user):
		return HttpResponseForbidden()
	album = get_object_or_404(GalleryAlbum, slug=slug)
	if request.method == 'POST':
		form = GalleryAlbumForm(request.POST, request.FILES, instance=album)
		formset = GalleryImageFormSet(request.POST, request.FILES, instance=album)
		if form.is_valid() and formset.is_valid():
			form.save()
			formset.save()
			messages.success(request, 'Album updated.')
			return redirect('students:gallery_detail', slug=album.slug)
	else:
		form = GalleryAlbumForm(instance=album)
		formset = GalleryImageFormSet(instance=album)
	return render(request, 'students/gallery_form.html', { 'form': form, 'formset': formset, 'title': 'Edit Album' })


@login_required
def gallery_delete(request, slug):
	if not user_is_admin(request.user):
		return HttpResponseForbidden()
	album = get_object_or_404(GalleryAlbum, slug=slug)
	if request.method == 'POST':
		album.delete()
		messages.success(request, 'Album deleted.')
		return redirect('students:gallery_list')
	return render(request, 'students/confirm_delete.html', { 'object': album })


# ---------- Students list/detail ----------
@login_required
def student_list(request):
	q = Q()
	class_name = request.GET.get('class_name') or ''
	section = request.GET.get('section') or ''
	roll_no = request.GET.get('roll_no') or ''
	if class_name:
		q &= Q(class_name__iexact=class_name)
	if section:
		q &= Q(section__iexact=section)
	if roll_no:
		q &= Q(roll_no__icontains=roll_no)

	if user_is_admin(request.user):
		qs = Student.objects.filter(q)
	else:
		qs = Student.objects.filter(q, is_approved=True)

	per_page = request.GET.get('per_page') or '20'
	if per_page not in ['20', '50', '100']:
		per_page = '20'
	paginator = Paginator(qs, int(per_page))
	page_number = request.GET.get('page')
	page_obj = paginator.get_page(page_number)

	start_index = (page_obj.number - 1) * int(per_page)
	view_mode = request.GET.get('view') or 'table'
	return render(request, 'students/student_list.html', {
		'page_obj': page_obj,
		'per_page': per_page,
		'start_index': start_index,
		'view_mode': view_mode,
		'class_name': class_name,
		'section': section,
		'roll_no': roll_no,
		'is_admin': user_is_admin(request.user),
	})


@login_required
def student_detail(request, pk):
	student = get_object_or_404(Student, pk=pk)
	if not user_is_admin(request.user) and not student.is_approved:
		raise Http404()
	return render(request, 'students/student_detail.html', {'student': student})


@login_required
def student_pdf(request, pk):
	student = get_object_or_404(Student, pk=pk)
	if not user_is_admin(request.user) and not student.is_approved:
		raise Http404()
	log = IDCardGenerationLog.objects.filter(student=student).order_by('-created_at').first()
	if not (log and log.pdf_file):
		raise Http404("No generated card found.")
	return FileResponse(log.pdf_file.open('rb'), as_attachment=True, filename=os.path.basename(log.pdf_file.name))


# ---------- Admin CRUD ----------
@login_required
def student_create(request):
	if not user_is_admin(request.user):
		return HttpResponseForbidden()
	if request.method == 'POST':
		form = StudentForm(request.POST, request.FILES)
		if form.is_valid():
			student = form.save()
			messages.success(request, "Student created.")
			return redirect('students:student_detail', pk=student.pk)
	else:
		form = StudentForm()
	return render(request, 'students/student_form.html', {'form': form, 'title': 'Add Student'})


@login_required
def student_edit(request, pk):
	if not user_is_admin(request.user):
		return HttpResponseForbidden()
	student = get_object_or_404(Student, pk=pk)
	if request.method == 'POST':
		form = StudentForm(request.POST, request.FILES, instance=student)
		if form.is_valid():
			form.save()
			messages.success(request, "Student updated.")
			return redirect('students:student_detail', pk=student.pk)
	else:
		form = StudentForm(instance=student)
	return render(request, 'students/student_form.html', {'form': form, 'title': 'Edit Student'})


@login_required
def student_delete(request, pk):
	if not user_is_admin(request.user):
		return HttpResponseForbidden()
	student = get_object_or_404(Student, pk=pk)
	if request.method == 'POST':
		student.delete()
		messages.success(request, "Student deleted.")
		return redirect('students:student_list')
	return render(request, 'students/confirm_delete.html', {'object': student})


# ---------- Excel upload ----------
@login_required
@transaction.atomic
def upload_excel(request):
	if not user_is_admin(request.user):
		return HttpResponseForbidden()
	from openpyxl import load_workbook

	if request.method == 'POST':
		form = ExcelUploadForm(request.POST, request.FILES)
		if form.is_valid():
			file = request.FILES['file']
			wb = load_workbook(filename=file, data_only=True)
			ws = wb.active
			header_row = next(ws.iter_rows(min_row=1, max_row=1, values_only=True))
			normalized_headers = [str(h or '').strip().lower() for h in header_row]
			# Synonyms mapping for flexible headers
			synonyms = {
				'name': ['name', 'student_name', 'full_name'],
				'roll_no': ['roll_no', 'roll', 'roll number', 'rollnumber'],
				'class_name': ['class_name', 'class', 'grade'],
				'section': ['section', 'sec'],
				'father_name': ['father_name', 'father', 'guardian', 'guardian_name'],
				'issue_date': ['issue_date', 'issue', 'issue date', 'issuedate'],
				'valid_till': ['valid_till', 'valid till', 'validity', 'validity_date', 'valid till date'],
				'mobile_no': ['mobile_no', 'mobile', 'phone', 'phone_no', 'phone number', 'contact'],
				'email': ['email', 'email_id', 'e-mail'],
				'address': ['address', 'addr', 'res_address', 'residential_address'],
				'image': ['image', 'photo', 'image_url', 'image path', 'image_path', 'photo_url', 'photo_path'],
			}
			# Build header index map for canonical fields
			header_index = {}
			for canonical, keys in synonyms.items():
				for k in keys:
					if k in normalized_headers:
						header_index[canonical] = normalized_headers.index(k)
						break
			# Required minimal fields
			required = ['name', 'roll_no', 'class_name', 'section']
			missing = [r for r in required if r not in header_index]
			if missing:
				messages.error(request, "Missing required headers: " + ", ".join(missing))
				return redirect('students:upload_excel')

			created = 0
			for row in ws.iter_rows(min_row=2, values_only=True):
				if not row or not row[0]:
					continue
				# Safely extract by header index
				def get_val(field):
					idx = header_index.get(field)
					return (row[idx] if idx is not None and idx < len(row) else None)
				data = {
					'name': get_val('name'),
					'roll_no': get_val('roll_no'),
					'class_name': get_val('class_name'),
					'section': get_val('section'),
					'father_name': get_val('father_name'),
					'issue_date': get_val('issue_date'),
					'valid_till': get_val('valid_till'),
					'mobile_no': get_val('mobile_no'),
					'email': get_val('email'),
					'address': get_val('address'),
					'image': get_val('image'),
				}
				try:
					student, _ = Student.objects.get_or_create(
						roll_no=str(data['roll_no']).strip(),
						class_name=str(data['class_name']).strip(),
						section=str(data['section']).strip(),
						defaults={
							'name': str(data['name']).strip(),
							'father_name': (str(data['father_name']).strip() if data['father_name'] else ''),
							'mobile_no': (str(data['mobile_no']).strip() if data['mobile_no'] else ''),
							'email': (str(data['email']).strip() if data['email'] else None),
							'issue_date': data['issue_date'],
							'valid_till': data['valid_till'],
							'address': (str(data['address']).strip() if data.get('address') else ''),
							'is_approved': True,
						}
					)
					# Handle image from URL or local file path
					image_value = data.get('image')
					if image_value and isinstance(image_value, str) and image_value.strip():
						path_or_url = image_value.strip()
						try:
							if path_or_url.lower().startswith('http://') or path_or_url.lower().startswith('https://'):
								resp = requests.get(path_or_url, timeout=10)
								if resp.status_code == 200:
									filename = os.path.basename(path_or_url.split('?')[0]) or f"student_{student.id}.jpg"
									student.image.save(filename, ContentFile(resp.content), save=True)
							else:
								# Treat as local path; try absolute, then relative to MEDIA_ROOT, then project root
								src_candidates = []
								src_candidates.append(path_or_url if os.path.isabs(path_or_url) else os.path.abspath(path_or_url))
								src_candidates.append(os.path.join(settings.MEDIA_ROOT, path_or_url))
								src_candidates.append(os.path.join(os.getcwd(), path_or_url))
								src_path = next((p for p in src_candidates if os.path.exists(p) and os.path.isfile(p)), None)
								if src_path:
									with open(src_path, 'rb') as f:
										content = f.read()
									filename = os.path.basename(src_path)
									student.image.save(filename, ContentFile(content), save=True)
						except Exception:
							# Ignore bad image paths/urls gracefully
							pass
					created += 1
				except Exception as e:
					messages.error(request, f"Error importing row (roll {data.get('roll_no')}): {e}")
			messages.success(request, f"Imported {created} students.")
			return redirect('students:student_list')
	else:
		form = ExcelUploadForm()
	return render(request, 'students/upload_excel.html', {'form': form})


# ---------- ID card generation / email / printed ----------
@login_required
def generate_card(request, student_id):
	if not user_is_admin(request.user):
		return HttpResponseForbidden()
	student = get_object_or_404(Student, pk=student_id)
	school = School.objects.first()
	filename, content = generate_id_card_pdf(student, school)
	log = IDCardGenerationLog.objects.create(student=student)
	log.pdf_file.save(filename, content, save=True)
	student.card_generated = True
	student.generated_at = datetime.now()
	student.save(update_fields=['card_generated', 'generated_at'])
	# If email exists, ask user whether to send now
	if student.email:
		return render(request, 'students/confirm_send_email.html', {
			'student_ids': [student.id],
			'logs': [log],
		})
	messages.success(request, "ID card generated.")
	return redirect('students:student_detail', pk=student.id)


@login_required
@transaction.atomic
def generate_cards_batch(request):
	if not user_is_admin(request.user):
		return HttpResponseForbidden()
	q = Q()
	class_name = request.GET.get('class_name') or ''
	section = request.GET.get('section') or ''
	roll_no = request.GET.get('roll_no') or ''
	if class_name:
		q &= Q(class_name__iexact=class_name)
	if section:
		q &= Q(section__iexact=section)
	if roll_no:
		q &= Q(roll_no__icontains=roll_no)

	qs = Student.objects.filter(q, is_approved=True)
	school = School.objects.first()
	logs = []
	for student in qs:
		filename, content = generate_id_card_pdf(student, school)
		log = IDCardGenerationLog.objects.create(student=student)
		log.pdf_file.save(filename, content, save=True)
		student.card_generated = True
		student.generated_at = datetime.now()
		student.save(update_fields=['card_generated', 'generated_at'])
		logs.append(log)

	student_ids_with_email = [lg.student.id for lg in logs if lg.student.email]
	if student_ids_with_email:
		return render(request, 'students/confirm_send_email.html', {
			'student_ids': student_ids_with_email,
			'logs': logs,
		})
	messages.success(request, f"Generated {len(logs)} ID cards.")
	return redirect('students:student_list')


@login_required
def send_idcards_email(request):
	if not user_is_admin(request.user):
		return HttpResponseForbidden()
	if request.method != 'POST':
		return redirect('students:student_list')
	ids = request.POST.getlist('student_ids')
	students = Student.objects.filter(id__in=ids)
	for s in students:
		log_obj = IDCardGenerationLog.objects.filter(student=s).order_by('-created_at').first()
		threading.Thread(target=_send_idcard_email_background, args=(s, log_obj), daemon=True).start()
	messages.success(request, f"Emails are being sent in the background to {students.count()} recipient(s).")
	return redirect('students:student_list')


@login_required
def mark_printed(request, log_id):
	if not user_is_admin(request.user):
		return HttpResponseForbidden()
	log = get_object_or_404(IDCardGenerationLog, pk=log_id)
	log.printed = True
	log.save(update_fields=['printed'])
	messages.success(request, "Marked as printed.")
	return redirect('students:student_detail', pk=log.student_id)


# ---------- School CRUD (admin) ----------
@login_required
def school_list(request):
	if not user_is_admin(request.user):
		return HttpResponseForbidden()
	schools = School.objects.all()
	return render(request, 'students/school_list.html', {'schools': schools})


@login_required
def school_create(request):
	if not user_is_admin(request.user):
		return HttpResponseForbidden()
	if request.method == 'POST':
		form = SchoolForm(request.POST, request.FILES)
		if form.is_valid():
			form.save()
			messages.success(request, "School created.")
			return redirect('students:school_list')
	else:
		form = SchoolForm()
	return render(request, 'students/school_form.html', {'form': form, 'title': 'Add School'})


@login_required
def school_edit(request, pk):
	if not user_is_admin(request.user):
		return HttpResponseForbidden()
	school = get_object_or_404(School, pk=pk)
	if request.method == 'POST':
		form = SchoolForm(request.POST, request.FILES, instance=school)
		if form.is_valid():
			form.save()
			messages.success(request, "School updated.")
			return redirect('students:school_list')
	else:
		form = SchoolForm(instance=school)
	return render(request, 'students/school_form.html', {'form': form, 'title': 'Edit School'})


@login_required
def school_delete(request, pk):
	if not user_is_admin(request.user):
		return HttpResponseForbidden()
	school = get_object_or_404(School, pk=pk)
	if request.method == 'POST':
		school.delete()
		messages.success(request, "School deleted.")
		return redirect('students:school_list')
	return render(request, 'students/confirm_delete.html', {'object': school})