# students/utils.py
import io
import os
from datetime import datetime
from django.conf import settings
from django.core.files.base import ContentFile
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.lib import colors

# Custom small size for ID cards (approx credit card 85.6 x 54 mm)
IDCARD_SIZE = (85.6 * mm, 54 * mm)

# Common back-side notice (edit as needed)
COMMON_NOTICE_LINES = [
	"This ID card is property of the school.",
	"If found, please return to the school office.",
	"The bearer is a student and should be treated respectfully.",
	"Tampering with this card is prohibited.",
]

def _draw_front_side(c, student, school, width, height):
	# Background gradient-like bands
	c.setFillColorRGB(0.96, 0.98, 1.0)
	c.rect(0, 0, width, height, stroke=0, fill=1)
	c.setFillColorRGB(0.12, 0.29, 0.67)
	c.rect(0, height - 10 * mm, width, 10 * mm, stroke=0, fill=1)
	c.setFillColorRGB(0.85, 0.90, 0.99)
	c.rect(0, height - 12 * mm, width, 2 * mm, stroke=0, fill=1)

	# School logo
	logo_w = 12 * mm
	logo_h = 10 * mm
	logo_x = 4 * mm
	logo_y = height - logo_h - 5 * mm
	if school and getattr(school, 'logo', None):
		try:
			c.drawImage(ImageReader(school.logo.path), logo_x, logo_y, width=logo_w, height=logo_h, preserveAspectRatio=True, mask='auto')
		except Exception:
			pass

	# School name
	c.setFillColor(colors.white)
	c.setFont("Helvetica-Bold", 10)
	name_x = logo_x + logo_w + 3 * mm
	c.drawString(name_x, height - 6.5 * mm, (school.name if school else "SCHOOL"))

	# Student photo frame
	photo_w = 18 * mm
	photo_h = 24 * mm
	photo_x = width - photo_w - 4 * mm
	photo_y = height - photo_h - 12 * mm
	try:
		if student.image and hasattr(student.image, 'path') and os.path.exists(student.image.path):
			c.drawImage(ImageReader(student.image.path), photo_x, photo_y, width=photo_w, height=photo_h, preserveAspectRatio=True, mask='auto')
		else:
			c.setStrokeColorRGB(0.75, 0.78, 0.8)
			c.rect(photo_x, photo_y, photo_w, photo_h, stroke=1, fill=0)
			c.setFillColor(colors.grey)
			c.setFont("Helvetica", 6)
			c.drawCentredString(photo_x + photo_w / 2.0, photo_y + photo_h / 2.0, "Photo")
	except Exception:
		pass

	# Details area panel
	panel_x = 4 * mm
	panel_y = 6 * mm
	panel_w = width - photo_w - 10 * mm
	panel_h = height - 16 * mm - 8 * mm
	c.setFillColorRGB(1, 1, 1)
	c.roundRect(panel_x, panel_y, panel_w, panel_h, 2 * mm, stroke=0, fill=1)
	c.setStrokeColorRGB(0.85, 0.87, 0.9)
	c.roundRect(panel_x, panel_y, panel_w, panel_h, 2 * mm, stroke=1, fill=0)

	# Student details
	line_y = height - 18 * mm
	c.setFillColor(colors.black)
	c.setFont("Helvetica-Bold", 8.5)
	c.drawString(panel_x + 2 * mm, line_y, f"{student.name}")

	c.setFont("Helvetica", 7)
	line_y -= 4.5 * mm
	c.drawString(panel_x + 2 * mm, line_y, f"Roll: {student.roll_no}")
	line_y -= 4.2 * mm
	c.drawString(panel_x + 2 * mm, line_y, f"Class: {student.class_name}   Section: {student.section}")
	if getattr(student, 'father_name', None):
		line_y -= 4.2 * mm
		c.drawString(panel_x + 2 * mm, line_y, f"Father: {student.father_name}")
	if getattr(student, 'mobile_no', None):
		line_y -= 4.2 * mm
		c.drawString(panel_x + 2 * mm, line_y, f"Mobile: {student.mobile_no}")
	if getattr(student, 'issue_date', None):
		line_y -= 4.2 * mm
		try:
			c.drawString(panel_x + 2 * mm, line_y, f"Issue: {student.issue_date.strftime('%d-%m-%Y')}")
		except Exception:
			c.drawString(panel_x + 2 * mm, line_y, f"Issue: {student.issue_date}")
	if getattr(student, 'valid_till', None):
		line_y -= 4.2 * mm
		try:
			c.drawString(panel_x + 2 * mm, line_y, f"Valid Till: {student.valid_till.strftime('%d-%m-%Y')}")
		except Exception:
			c.drawString(panel_x + 2 * mm, line_y, f"Valid Till: {student.valid_till}")

	# Footer stripe
	c.setFillColorRGB(0.12, 0.29, 0.67)
	c.rect(0, 0, width, 4 * mm, stroke=0, fill=1)


def _draw_back_side(c, student, school, width, height):
	# Background
	c.setFillColorRGB(1, 1, 1)
	c.rect(0, 0, width, height, stroke=0, fill=1)

	# Header band
	c.setFillColorRGB(0.12, 0.29, 0.67)
	c.rect(0, height - 8 * mm, width, 8 * mm, stroke=0, fill=1)
	c.setFillColor(colors.white)
	c.setFont("Helvetica-Bold", 9)
	c.drawCentredString(width / 2.0, height - 5 * mm, "IMPORTANT NOTICE")

	# Notice text
	c.setFillColor(colors.black)
	c.setFont("Helvetica", 7)
	n_y = height - 14 * mm
	for line in COMMON_NOTICE_LINES:
		c.drawString(4 * mm, n_y, f"• {line}")
		n_y -= 4.2 * mm

	# Address/contact (if available)
	addr_lines = []
	if getattr(school, 'address', None):
		addr_lines.append(str(school.address))
	if getattr(school, 'contact', None):
		addr_lines.append(f"Contact: {school.contact}")
	if addr_lines:
		c.setFont("Helvetica-Bold", 7)
		c.drawString(4 * mm, 8 * mm, "School Office")
		c.setFont("Helvetica", 7)
		y = 5 * mm
		for ln in addr_lines:
			c.drawString(4 * mm, y, ln[:48])
			y -= 3.6 * mm


def generate_id_card_pdf(student, school):
	"""
	Generates a two-page (front/back) ID card PDF and returns (filename, ContentFile).
	"""
	buffer = io.BytesIO()
	c = canvas.Canvas(buffer, pagesize=IDCARD_SIZE)
	width, height = IDCARD_SIZE

	# Front
	_draw_front_side(c, student, school, width, height)
	c.showPage()

	# Back
	_draw_back_side(c, student, school, width, height)
	c.showPage()

	c.save()
	pdf_bytes = buffer.getvalue()
	buffer.close()

	filename = f"idcard_{student.id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
	return filename, ContentFile(pdf_bytes)