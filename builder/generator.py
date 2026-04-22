"""
ATS-safe CV/Resume generator using python-docx.
Black and white only. No tables, no text boxes, no columns.
"""
import io
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Twips
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


BLACK = RGBColor(0, 0, 0)
FONT = "Arial"


def _set_font(run, size, bold=False, italic=False):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.color.rgb = BLACK
    run.font.bold = bold
    run.font.italic = italic


def _add_rule(doc):
    """Horizontal rule via bottom border on an empty paragraph."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), '000000')
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p


def _section_heading(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run(text.upper())
    _set_font(run, 11, bold=True)
    return p


def _plain(doc, text, size=10, bold=False, italic=False, center=False, before=2, after=2):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    _set_font(run, size, bold=bold, italic=italic)
    return p


def _label_value(doc, label, value, size=10):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    r1 = p.add_run(label + ": ")
    _set_font(r1, size, bold=True)
    r2 = p.add_run(value)
    _set_font(r2, size)
    return p


def _bullet(doc, text, size=10):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.left_indent = Inches(0.25)
    # Clear default bullet and use hyphen for ATS safety
    p.clear()
    run = p.add_run('- ' + text)
    _set_font(run, size)
    return p


def _job_header(doc, title, company, location, dates, size=10):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    r1 = p.add_run(title)
    _set_font(r1, size, bold=True)
    r2 = p.add_run(f"  |  {company}  |  {location}  |  {dates}")
    _set_font(r2, size)
    return p


def _set_margins(doc, top=1.0, bottom=1.0, left=1.0, right=1.0):
    for section in doc.sections:
        section.top_margin = Inches(top)
        section.bottom_margin = Inches(bottom)
        section.left_margin = Inches(left)
        section.right_margin = Inches(right)


# ─────────────────────────────────────────────
# CV GENERATOR
# ─────────────────────────────────────────────

def generate_cv(data):
    doc = Document()
    _set_margins(doc, 0.85, 0.85, 0.9, 0.9)

    # ── Header
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(data['full_name'].upper())
    _set_font(r, 18, bold=True)

    _plain(doc, data['title'], size=11, center=True, before=0, after=2)

    contact_parts = [data['location']]
    if data.get('email'): contact_parts.append(data['email'])
    if data.get('phone'): contact_parts.append(data['phone'])
    if data.get('portfolio'): contact_parts.append(data['portfolio'])
    if data.get('github'): contact_parts.append(data['github'])
    if data.get('linkedin'): contact_parts.append(data['linkedin'])
    _plain(doc, '  |  '.join(contact_parts), size=9, center=True, before=0, after=4)

    _add_rule(doc)

    # ── Summary
    _section_heading(doc, 'Professional Summary')
    _plain(doc, data['summary'], size=10, before=3, after=3)
    _add_rule(doc)

    # ── Skills
    _section_heading(doc, 'Core Competencies & Technical Skills')
    for skill in data['skills']:
        _label_value(doc, skill['category'], skill['items'])
    _add_rule(doc)

    # ── Experience
    _section_heading(doc, 'Professional Experience')
    for job in data['experience']:
        _job_header(doc, job['title'], job['employer'], job['location'], job['dates'])
        if job.get('description'):
            _plain(doc, job['description'], size=10, before=2, after=2)
        for b in job.get('bullets', []):
            if b.strip():
                _bullet(doc, b)
    _add_rule(doc)

    # ── Projects
    _section_heading(doc, 'Key Projects')
    for proj in data['projects']:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(5)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(proj['name'])
        _set_font(r, 10, bold=True)
        _plain(doc, proj['description'], size=10, before=2, after=4)
    _add_rule(doc)

    # ── Education
    _section_heading(doc, 'Education')
    for edu in data['education']:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(2)
        r1 = p.add_run(edu['degree'])
        _set_font(r1, 10, bold=True)
        r2 = p.add_run(f"  |  {edu['institution']}  |  {edu['year']}")
        _set_font(r2, 10)
        if edu.get('classification'):
            _plain(doc, f"Classification: {edu['classification']}", size=10, before=1, after=1)
        if edu.get('coursework'):
            _plain(doc, f"Relevant coursework: {edu['coursework']}", size=10, before=1, after=2)
    _add_rule(doc)

    # ── Certifications
    if data.get('certifications'):
        _section_heading(doc, 'Certifications & Continuous Development')
        for cert in data['certifications']:
            if cert.strip():
                _bullet(doc, cert)
        _add_rule(doc)

    # ── Additional
    _section_heading(doc, 'Additional Information')
    if data.get('languages'):
        _label_value(doc, 'Languages', data['languages'])
    if data.get('availability'):
        _label_value(doc, 'Availability', data['availability'])
    if data.get('work_auth'):
        _label_value(doc, 'Work Authorization', data['work_auth'])

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf


# ─────────────────────────────────────────────
# RESUME GENERATOR (concise, 1–2 pages)
# ─────────────────────────────────────────────

def generate_resume(data):
    doc = Document()
    _set_margins(doc, 0.75, 0.75, 0.85, 0.85)

    # ── Header
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(data['full_name'].upper())
    _set_font(r, 16, bold=True)

    _plain(doc, data['title'], size=10, center=True, before=0, after=2)

    contact_parts = [data['location']]
    if data.get('email'): contact_parts.append(data['email'])
    if data.get('phone'): contact_parts.append(data['phone'])
    if data.get('portfolio'): contact_parts.append(data['portfolio'])
    if data.get('github'): contact_parts.append(data['github'])
    if data.get('linkedin'): contact_parts.append(data['linkedin'])
    _plain(doc, '  |  '.join(contact_parts), size=9, center=True, before=0, after=3)

    _add_rule(doc)

    # ── Summary
    _section_heading(doc, 'Summary')
    _plain(doc, data['summary'], size=10, before=2, after=3)
    _add_rule(doc)

    # ── Skills (compact inline format)
    _section_heading(doc, 'Technical Skills')
    for skill in data['skills']:
        _label_value(doc, skill['category'], skill['items'], size=9)
    _add_rule(doc)

    # ── Experience
    _section_heading(doc, 'Professional Experience')
    for job in data['experience']:
        _job_header(doc, job['title'], job['employer'], job['location'], job['dates'], size=10)
        for b in job.get('bullets', []):
            if b.strip():
                _bullet(doc, b, size=9)
    _add_rule(doc)

    # ── Projects (condensed)
    _section_heading(doc, 'Selected Projects')
    for proj in data['projects']:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(1)
        r = p.add_run(proj['name'] + ': ')
        _set_font(r, 9, bold=True)
        r2 = p.add_run(proj.get('short_description') or proj['description'][:200])
        _set_font(r2, 9)
    _add_rule(doc)

    # ── Education
    _section_heading(doc, 'Education')
    for edu in data['education']:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(2)
        r1 = p.add_run(edu['degree'])
        _set_font(r1, 10, bold=True)
        r2 = p.add_run(f"  |  {edu['institution']}  |  {edu['year']}")
        _set_font(r2, 10)
        if edu.get('classification'):
            _plain(doc, f"Classification: {edu['classification']}", size=9, before=1, after=1)
    _add_rule(doc)

    # ── Certifications compact
    if data.get('certifications'):
        _section_heading(doc, 'Certifications')
        _plain(doc, '  |  '.join(c for c in data['certifications'] if c.strip()), size=9, before=2, after=2)

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf
