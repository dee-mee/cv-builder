import zipfile
import io
from django.utils.text import slugify
from django.shortcuts import render, redirect
from django.http import HttpResponse
from .generator import generate_cv, generate_resume


def _get_session_data(request):
    return request.session.get('cv_data', {})


def _save_session_data(request, key, value):
    data = _get_session_data(request)
    data[key] = value
    request.session['cv_data'] = data
    request.session.modified = True


# ── Step 1: Personal Info
def _safe_filename_slug(value):
    slug = slugify(value or '').replace('-', '_')[:80].strip('_')
    return slug or 'document'


def step1(request):
    if request.method == 'POST':
        info = {
            'full_name': request.POST.get('full_name', ''),
            'title': request.POST.get('title', ''),
            'location': request.POST.get('location', ''),
            'email': request.POST.get('email', ''),
            'phone': request.POST.get('phone', ''),
            'portfolio': request.POST.get('portfolio', ''),
            'github': request.POST.get('github', ''),
            'linkedin': request.POST.get('linkedin', ''),
            'summary': request.POST.get('summary', ''),
        }
        _save_session_data(request, 'personal', info)
        return redirect('step2')
    saved = _get_session_data(request).get('personal', {})
    return render(request, 'builder/step1.html', {'saved': saved, 'step': 1})


# ── Step 2: Skills
def step2(request):
    if request.method == 'POST':
        categories = request.POST.getlist('skill_category')
        items = request.POST.getlist('skill_items')
        skills = [{'category': c, 'items': i} for c, i in zip(categories, items) if c.strip()]
        _save_session_data(request, 'skills', skills)
        return redirect('step3')
    saved = _get_session_data(request).get('skills', [])
    return render(request, 'builder/step2.html', {'saved': saved, 'step': 2})


# ── Step 3: Experience
def step3(request):
    if request.method == 'POST':
        titles = request.POST.getlist('job_title')
        employers = request.POST.getlist('employer')
        locations = request.POST.getlist('job_location')
        dates_list = request.POST.getlist('job_dates')
        descriptions = request.POST.getlist('job_description')
        bullets_raw = request.POST.getlist('job_bullets')

        experience = []
        for i in range(len(titles)):
            if titles[i].strip():
                raw = bullets_raw[i] if i < len(bullets_raw) else ''
                bullets = [b.strip() for b in raw.split('\n') if b.strip()]
                experience.append({
                    'title': titles[i],
                    'employer': employers[i] if i < len(employers) else '',
                    'location': locations[i] if i < len(locations) else '',
                    'dates': dates_list[i] if i < len(dates_list) else '',
                    'description': descriptions[i] if i < len(descriptions) else '',
                    'bullets': bullets,
                })
        _save_session_data(request, 'experience', experience)
        return redirect('step4')
    saved = _get_session_data(request).get('experience', [])
    return render(request, 'builder/step3.html', {'saved': saved, 'step': 3})


# ── Step 4: Projects
def step4(request):
    if request.method == 'POST':
        names = request.POST.getlist('proj_name')
        descs = request.POST.getlist('proj_description')
        short_descs = request.POST.getlist('proj_short')

        projects = []
        for i in range(len(names)):
            if names[i].strip():
                projects.append({
                    'name': names[i],
                    'description': descs[i] if i < len(descs) else '',
                    'short_description': short_descs[i] if i < len(short_descs) else '',
                })
        _save_session_data(request, 'projects', projects)
        return redirect('step5')
    saved = _get_session_data(request).get('projects', [])
    return render(request, 'builder/step4.html', {'saved': saved, 'step': 4})


# ── Step 5: Education + Extras + Generate
def step5(request):
    if request.method == 'POST':
        degrees = request.POST.getlist('degree')
        institutions = request.POST.getlist('institution')
        years = request.POST.getlist('grad_year')
        classifications = request.POST.getlist('classification')
        courseworks = request.POST.getlist('coursework')

        education = []
        for i in range(len(degrees)):
            if degrees[i].strip():
                education.append({
                    'degree': degrees[i],
                    'institution': institutions[i] if i < len(institutions) else '',
                    'year': years[i] if i < len(years) else '',
                    'classification': classifications[i] if i < len(classifications) else '',
                    'coursework': courseworks[i] if i < len(courseworks) else '',
                })

        certs_raw = request.POST.get('certifications', '')
        certifications = [c.strip() for c in certs_raw.split('\n') if c.strip()]

        extras = {
            'languages': request.POST.get('languages', ''),
            'availability': request.POST.get('availability', ''),
            'work_auth': request.POST.get('work_auth', ''),
        }

        doc_type = request.POST.get('doc_type', 'both')

        _save_session_data(request, 'education', education)
        _save_session_data(request, 'certifications', certifications)
        _save_session_data(request, 'extras', extras)
        _save_session_data(request, 'doc_type', doc_type)

        return redirect('generate')

    saved_edu = _get_session_data(request).get('education', [])
    saved_certs = _get_session_data(request).get('certifications', [])
    saved_extras = _get_session_data(request).get('extras', {})
    return render(request, 'builder/step5.html', {
        'saved_edu': saved_edu,
        'saved_certs': '\n'.join(saved_certs),
        'saved_extras': saved_extras,
        'step': 5,
    })


# ── Generate & Download
def generate(request):
    raw = _get_session_data(request)
    if not raw.get('personal'):
        return redirect('step1')

    personal = raw.get('personal', {})
    extras = raw.get('extras', {})

    data = {
        **personal,
        **extras,
        'skills': raw.get('skills', []),
        'experience': raw.get('experience', []),
        'projects': raw.get('projects', []),
        'education': raw.get('education', []),
        'certifications': raw.get('certifications', []),
    }

    doc_type = raw.get('doc_type', 'both')
    name_slug = _safe_filename_slug(personal.get('full_name'))

    if doc_type == 'cv':
        buf = generate_cv(data)
        response = HttpResponse(buf.read(), content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
        response['Content-Disposition'] = f'attachment; filename="{name_slug}_cv.docx"'
        return response

    elif doc_type == 'resume':
        buf = generate_resume(data)
        response = HttpResponse(buf.read(), content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
        response['Content-Disposition'] = f'attachment; filename="{name_slug}_resume.docx"'
        return response

    else:  # both
        zip_buf = io.BytesIO()
        with zipfile.ZipFile(zip_buf, 'w', zipfile.ZIP_DEFLATED) as zf:
            cv_buf = generate_cv(data)
            zf.writestr(f'{name_slug}_cv.docx', cv_buf.read())
            resume_buf = generate_resume(data)
            zf.writestr(f'{name_slug}_resume.docx', resume_buf.read())
        zip_buf.seek(0)
        response = HttpResponse(zip_buf.read(), content_type='application/zip')
        response['Content-Disposition'] = f'attachment; filename="{name_slug}_cv_and_resume.zip"'
        return response
