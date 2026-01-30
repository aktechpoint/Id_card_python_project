# from django.contrib import admin

# # Register your models here.

from django.contrib import admin
from .models import (
    Student, School, IDCardGenerationLog,
    Course, CourseImage, StudentReview,
    GalleryAlbum, GalleryImage,
)

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('name','roll_no','class_name','section','card_generated')

admin.site.register(School)
admin.site.register(IDCardGenerationLog)


class CourseImageInline(admin.TabularInline):
    model = CourseImage
    extra = 1


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "price", "start_date", "is_active")
    list_filter = ("is_active", "start_date")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [CourseImageInline]


@admin.register(StudentReview)
class StudentReviewAdmin(admin.ModelAdmin):
    list_display = ("student_name", "course", "rating", "is_approved", "created_at")
    list_filter = ("is_approved", "rating")
    search_fields = ("student_name", "comment")


class GalleryImageInline(admin.TabularInline):
    model = GalleryImage
    extra = 1


@admin.register(GalleryAlbum)
class GalleryAlbumAdmin(admin.ModelAdmin):
    list_display = ("title", "is_active")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [GalleryImageInline]
