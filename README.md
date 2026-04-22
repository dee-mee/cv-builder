# CV Builder

A Django web application that generates ATS-optimised CV and Resume documents (.docx) from a multi-step form.

## Features

- 5-step form: Personal Info → Skills → Experience → Projects → Education
- Generates a full **CV** (multi-page), a concise **Resume** (1–2 pages), or **both** as a ZIP
- ATS-safe output: plain black & white, no tables, no columns, no text boxes
- Session-based — no database required for user data
- Runs entirely on Django + python-docx, no external services

## Setup

```bash
# Clone the repo
git clone https://github.com/dee-mee/cv-builder.git
cd cv-builder

# Create virtual environment
python3 -m venv venv
source venv/bin/activate   # Linux/Mac
# venv\Scripts\activate    # Windows

# Install dependencies
pip install -r requirements.txt

# Run migrations
python3 manage.py migrate

# Start server
python3 manage.py runserver
```

Then open http://127.0.0.1:8000 in your browser.

## Project Structure

```
cv_builder/
├── builder/
│   ├── templates/builder/   # HTML templates (5 steps + base)
│   ├── generator.py         # CV and Resume docx generation logic
│   ├── views.py             # Step views + generate/download view
│   ├── urls.py
│   └── context_processors.py
├── config/
│   ├── settings.py
│   └── urls.py
├── requirements.txt
└── README.md
```

## Tech Stack

- Python 3.10+
- Django 4.2+
- python-docx
- TailwindCSS (CDN, no build step)
