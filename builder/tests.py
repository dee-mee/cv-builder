import io
import zipfile

from django.test import TestCase
from django.urls import reverse


class GenerateDocumentTests(TestCase):
    def _set_cv_data(self, full_name='Ada Lovelace', doc_type='both'):
        session = self.client.session
        session['cv_data'] = {
            'personal': {
                'full_name': full_name,
                'title': 'Software Engineer',
                'location': 'Nairobi',
                'email': 'ada@example.com',
                'phone': '',
                'portfolio': '',
                'github': '',
                'linkedin': '',
                'summary': 'Builds reliable software systems.',
            },
            'skills': [{'category': 'Languages', 'items': 'Python, Django'}],
            'experience': [{
                'title': 'Engineer',
                'employer': 'Acme',
                'location': 'Remote',
                'dates': '2024 - Present',
                'description': '',
                'bullets': ['Built APIs', 'Improved CI'],
            }],
            'projects': [{
                'name': 'CV Builder',
                'description': 'Generated Word documents from form data.',
                'short_description': 'Document generator.',
            }],
            'education': [{
                'degree': 'BSc Computer Science',
                'institution': 'Example University',
                'year': '2025',
                'classification': '',
                'coursework': '',
            }],
            'certifications': ['Docker'],
            'extras': {
                'languages': 'English',
                'availability': 'Immediately',
                'work_auth': 'Remote',
            },
            'doc_type': doc_type,
        }
        session.save()

    def test_generate_redirects_to_step1_without_personal_data(self):
        response = self.client.get(reverse('generate'))

        self.assertRedirects(response, reverse('step1'))

    def test_cv_download_uses_sanitized_filename(self):
        self._set_cv_data(full_name='../../evil', doc_type='cv')

        response = self.client.get(reverse('generate'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response['Content-Disposition'],
            'attachment; filename="evil_cv.docx"',
        )

    def test_resume_download_uses_sanitized_filename(self):
        self._set_cv_data(full_name='Ada Lovelace / Test', doc_type='resume')

        response = self.client.get(reverse('generate'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response['Content-Disposition'],
            'attachment; filename="ada_lovelace_test_resume.docx"',
        )

    def test_zip_download_uses_sanitized_filename_and_member_names(self):
        self._set_cv_data(full_name='Ada Lovelace / Test', doc_type='both')

        response = self.client.get(reverse('generate'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response['Content-Disposition'],
            'attachment; filename="ada_lovelace_test_cv_and_resume.zip"',
        )

        archive = zipfile.ZipFile(io.BytesIO(response.content))
        self.assertEqual(
            archive.namelist(),
            [
                'ada_lovelace_test_cv.docx',
                'ada_lovelace_test_resume.docx',
            ],
        )

    def test_empty_name_uses_document_filename_fallback(self):
        self._set_cv_data(full_name='///', doc_type='cv')

        response = self.client.get(reverse('generate'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response['Content-Disposition'],
            'attachment; filename="document_cv.docx"',
        )
