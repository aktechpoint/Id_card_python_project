# # Create your models here.
# from django.db import models
from django.utils import timezone

# class School(models.Model):
#     name = models.CharField(max_length=200, default="My School")
#     logo = models.ImageField(upload_to='school_logo/', null=True, blank=True)
#     address = models.TextField(blank=True)
#     contact = models.CharField(max_length=50, blank=True)

#     def __str__(self):
#         return self.name

# class Student(models.Model):
#     name = models.CharField(max_length=255)
#     roll_no = models.CharField(max_length=50)
#     class_name = models.CharField(max_length=50)   
#     section = models.CharField(max_length=10)     
#     father_name = models.CharField(max_length=255, blank=True)
#     image = models.ImageField(upload_to='students/', null=True, blank=True)
#     issue_date = models.DateField(null=True, blank=True)
#     valid_till = models.DateField(null=True, blank=True)
#     mobile_no = models.CharField(max_length=20, blank=True)
#     email = models.EmailField(max_length=100, unique=True, blank=True, null=True)
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
#     card_generstart se ated = models.BooleanField(default=False)
#     generated_at = models.DateTimeField(null=True, blank=True)
    

#     def __str__(self):
#         return f"{self.name} - {self.roll_no}"

# class IDCardGenerationLog(models.Model):
#     student = models.ForeignKey(Student, on_delete=models.CASCADE)
#     pdf_file = models.FileField(upload_to='generated_cards/', null=True, blank=True)
#     created_at = models.DateTimeField(auto_now_add=True)
#     sent_email = models.BooleanField(default=False)

#     def __str__(self):
#         return f"Card for {self.student} at {self.created_at}"


# students/models.py
from django.conf import settings
from django.db import models

class School(models.Model):
    name = models.CharField(max_length=200, default="My School")
    logo = models.ImageField(upload_to='school_logo/', null=True, blank=True)
    address = models.TextField(blank=True)
    contact = models.CharField(max_length=50, blank=True)
    email = models.EmailField(max_length=100, blank=True, null=True)  # not unique to allow blanks


    def __str__(self):
        return self.name

# class Student(models.Model):
#     name = models.CharField(max_length=255)
#     roll_no = models.CharField(max_length=50)
#     class_name = models.CharField(max_length=50)
#     section = models.CharField(max_length=10)
#     father_name = models.CharField(max_length=255, blank=True)
#     image = models.ImageField(upload_to='students/', null=True, blank=True)
#     issue_date = models.DateField(null=True, blank=True)
#     valid_till = models.DateField(null=True, blank=True)
#     mobile_no = models.CharField(max_length=20, blank=True)
#     email = models.EmailField(max_length=100, blank=True, null=True)  # not unique to allow blanks
#     address = models.TextField(blank=True)  # Added address field
#     is_approved = models.BooleanField(default=False)
#     bloodGroutp = models.CharField(max_length=5, blank=True)  # Added bloodGroup field
#     created_by = models.ForeignKey(
#         settings.AUTH_USER_MODEL,
#         null=True,
#         blank=True,
#         on_delete=models.SET_NULL,
#         related_name='created_students'
#     )
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
#     card_generated = models.BooleanField(default=False)
#     generated_at = models.DateTimeField(null=True, blank=True)

#     class Meta:
#         constraints = [
#             models.UniqueConstraint(
#                 fields=['roll_no', 'class_name', 'section'],
#                 name='unique_roll_per_class_section'
#             )
#         ]
#         ordering = ['class_name', 'section', 'roll_no', 'name']

#     def __str__(self):
#         return f"{self.name} - {self.roll_no}"

from django.conf import settings
from django.db import models
from django.utils import timezone

class Student(models.Model):
    # Link to user
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='student'
    )
    
    name = models.CharField(max_length=255)
    roll_no = models.CharField(max_length=50)
    class_name = models.CharField(max_length=50)
    section = models.CharField(max_length=10)
    father_name = models.CharField(max_length=255, blank=True)
    image = models.ImageField(upload_to='students/', null=True, blank=True)
    issue_date = models.DateField(null=True, blank=True)
    valid_till = models.DateField(null=True, blank=True)
    mobile_no = models.CharField(max_length=20, blank=True)
    email = models.EmailField(max_length=100, blank=True, null=True)
    address = models.TextField(blank=True)
    is_approved = models.BooleanField(default=False)
    bloodGroutp = models.CharField(max_length=5, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='created_students'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    card_generated = models.BooleanField(default=False)
    generated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['roll_no', 'class_name', 'section'],
                name='unique_roll_per_class_section'
            )
        ]
        ordering = ['class_name', 'section', 'roll_no', 'name']

    def __str__(self):
        return f"{self.name} - {self.roll_no}"



class IDCardGenerationLog(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    pdf_file = models.FileField(upload_to='generated_cards/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    sent_email = models.BooleanField(default=False)
    printed = models.BooleanField(default=False)

    def __str__(self):
        return f"Card for {self.student} at {self.created_at}"


# ---------- Courses / Reviews / Gallery ----------
class Course(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    short_description = models.TextField(blank=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    thumbnail = models.ImageField(upload_to='courses/thumbnails/', null=True, blank=True)
    syllabus_pdf = models.FileField(upload_to='courses/syllabus/', null=True, blank=True)
    start_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['title']

    def __str__(self):
        return self.title


class CourseImage(models.Model):
    course = models.ForeignKey(Course, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='courses/images/')
    caption = models.CharField(max_length=200, blank=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', 'id']

    def __str__(self):
        return f"Image of {self.course.title}"


class StudentReview(models.Model):
    course = models.ForeignKey(Course, related_name='reviews', on_delete=models.CASCADE, null=True, blank=True)
    student_name = models.CharField(max_length=100)
    rating = models.PositiveSmallIntegerField(default=5)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.student_name} - {self.rating}"


class GalleryAlbum(models.Model):
    title = models.CharField(max_length=150)
    slug = models.SlugField(unique=True)
    cover_image = models.ImageField(upload_to='gallery/covers/', null=True, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['title']

    def __str__(self):
        return self.title


class GalleryImage(models.Model):
    album = models.ForeignKey(GalleryAlbum, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='gallery/images/')
    caption = models.CharField(max_length=200, blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['sort_order', 'id']

    def __str__(self):
        return f"{self.album.title} image"

        # students/models.py

class Enrollment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)

    # Payment fields
    payment_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_status = models.CharField(
        max_length=20,
        choices=[('pending', 'Pending'), ('completed', 'Completed'), ('failed', 'Failed')],
        default='pending'
    )
    payment_date = models.DateTimeField(null=True, blank=True)
    transaction_id = models.CharField(max_length=100, blank=True, null=True)  # optional for tracking

    class Meta:
        unique_together = ('student', 'course')

    def __str__(self):
        return f"{self.student.name} enrolled in {self.course.title} ({self.payment_status})"
