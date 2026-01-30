# from django import forms
# from .models import Student
# from django.contrib.auth.forms import AuthenticationForm

# class ExcelUploadForm(forms.Form):
#     excel_file = forms.FileField()

# class StudentForm(forms.ModelForm):
#     class Meta:
#         model = Student
#         fields = ['name','roll_no','class_name','section','father_name','image','issue_date','valid_till','mobile_no']

# class LoginForm(AuthenticationForm):
#     pass

# students/forms.py
from django import forms
from django.forms import inlineformset_factory
from .models import Student, School, Course, CourseImage, GalleryAlbum, GalleryImage

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'name', 'roll_no', 'class_name', 'section', 'father_name',
            'image', 'issue_date', 'valid_till', 'mobile_no', 'email', 'bloodGroutp', 'is_approved'
        ]
        widgets = {
            'image': forms.ClearableFileInput(attrs={
                'accept': 'image/*',
                'capture': 'environment',
            })
        }

class StudentSubmitForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'name', 'roll_no', 'class_name', 'section', 'father_name',
            'image', 'mobile_no', 'email', 'address', 'bloodGroutp'
        ]
        widgets = {
            'image': forms.ClearableFileInput(attrs={
                'accept': 'image/*',
                'capture': 'environment',
            })
        }

class ExcelUploadForm(forms.Form):
    file = forms.FileField(help_text="Upload .xlsx file with headers: name, roll_no, class_name, section, father_name, issue_date, valid_till, mobile_no, email")

class SchoolForm(forms.ModelForm):
    class Meta:
        model = School
        fields = ['name', 'logo', 'address', 'contact']


# ---------- Course / Gallery admin forms ----------
class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = [
            'title', 'slug', 'short_description', 'description', 'price',
            'thumbnail', 'syllabus_pdf', 'start_date', 'is_active'
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'w-full px-3 py-2 border border-gray-300 rounded'}),
            'slug': forms.TextInput(attrs={'class': 'w-full px-3 py-2 border border-gray-300 rounded'}),
            'price': forms.NumberInput(attrs={'class': 'w-full px-3 py-2 border border-gray-300 rounded', 'step': '0.01'}),
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': 'w-full px-3 py-2 border border-gray-300 rounded'}),
            'short_description': forms.Textarea(attrs={'class': 'w-full px-3 py-2 border border-gray-300 rounded', 'rows': 3}),
            'description': forms.Textarea(attrs={'class': 'w-full px-3 py-2 border border-gray-300 rounded', 'rows': 6}),
        }


CourseImageFormSet = inlineformset_factory(
    parent_model=Course,
    model=CourseImage,
    fields=['image', 'caption', 'sort_order'],
    extra=3,
    can_delete=True
)


class GalleryAlbumForm(forms.ModelForm):
    class Meta:
        model = GalleryAlbum
        fields = ['title', 'slug', 'cover_image', 'description', 'is_active']


GalleryImageFormSet = inlineformset_factory(
    parent_model=GalleryAlbum,
    model=GalleryImage,
    fields=['image', 'caption', 'sort_order'],
    extra=4,
    can_delete=True
)

from django import forms
from .models import Student

class StudentProfileForm(forms.ModelForm):
    confirm_email = forms.EmailField(required=True, label="Confirm Email")

    class Meta:
        model = Student
        fields = [
            'name',
            'roll_no',
            'class_name',
            'section',
            'father_name',
            'mobile_no',
            'email',
            'image',
            'address',
            'bloodGroutp',
        ]
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'roll_no': forms.TextInput(attrs={'class': 'form-control'}),
            'class_name': forms.TextInput(attrs={'class': 'form-control'}),
            'section': forms.TextInput(attrs={'class': 'form-control'}),
            'father_name': forms.TextInput(attrs={'class': 'form-control'}),
            'mobile_no': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'bloodGroutp': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        confirm_email = cleaned_data.get("confirm_email")

        if email and confirm_email and email != confirm_email:
            self.add_error('confirm_email', "Email addresses must match")
        return cleaned_data
