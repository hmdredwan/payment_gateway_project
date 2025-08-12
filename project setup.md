Django REST Project Setup
This guide sets up a Django project with aamarPay payment integration, file upload processing with Celery, RESTful APIs, and a Bootstrap-based frontend. Dockerization is included for easy deployment.
Project Structure
payment_file_upload/
├── manage.py
├── payment_file_upload/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── core/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── tasks.py
│   ├── serializers.py
│   └── templates/
│       └── core/
│           ├── base.html
│           └── dashboard.html
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env

Step 1: Requirements
Create requirements.txt to list dependencies.

Django==4.2.16
djangorestframework==3.15.2
django-environ==0.11.2
requests==2.32.3
python-docx==1.1.2
celery==5.4.0
redis==5.0.8
mysqlclient==2.2.4
django-bootstrap5==24.3