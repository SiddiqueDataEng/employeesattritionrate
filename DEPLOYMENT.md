# Deployment Guide

This guide covers various deployment options for the Employee Attrition Prediction System - Pakistan Edition.

## Table of Contents
- [Quick Start](#quick-start)
- [Local Development](#local-development)
- [Docker Deployment](#docker-deployment)
- [Heroku Deployment](#heroku-deployment)
- [AWS Deployment](#aws-deployment)
- [Production Checklist](#production-checklist)
- [Monitoring & Maintenance](#monitoring--maintenance)

## Quick Start

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)
- Git

### One-Command Setup
```bash
git clone <repository-url>
cd employee-attrition-pakistan
python setup.py
```

This will:
- Install all dependencies
- Set up the database
- Load sample Pakistani data
- Train the ML model
- Collect static files

## Local Development

### Manual Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd employee-attrition-pakistan
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
# Create .env file
echo "DEBUG=True" > .env
echo "SECRET_KEY=your-secret-key-here" >> .env
```

5. **Run migrations**
```bash
cd mysite
python manage.py migrate --settings=mysite.settings_enhanced
```

6. **Load sample data**
```bash
python manage.py load_pakistani_data --settings=mysite.settings_enhanced
```

7. **Train ML model**
```bash
python manage.py train_model --settings=mysite.settings_enhanced
```

8. **Create superuser**
```bash
python manage.py createsuperuser --settings=mysite.settings_enhanced
```

9. **Start development server**
```bash
python manage.py runserver --settings=mysite.settings_enhanced
```

Visit http://127.0.0.1:8000/ to access the application.

## Docker Deployment

### Using Docker Compose (Recommended)

1. **Clone and navigate to project**
```bash
git clone <repository-url>
cd employee-attrition-pakistan
```

2. **Build and run with Docker Compose**
```bash
docker-compose up --build
```

This will:
- Build the application container
- Set up PostgreSQL database
- Run migrations automatically
- Start the application on port 8000

3. **Access the application**
- Web interface: http://localhost:8000
- Admin panel: http://localhost:8000/admin

### Manual Docker Build

1. **Build the image**
```bash
docker build -t attrition-predictor .
```

2. **Run the container**
```bash
docker run -p 8000:8000 -e DEBUG=True attrition-predictor
```

### Docker Production Setup

1. **Create production docker-compose.yml**
```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "80:8000"
    environment:
      - DEBUG=False
      - SECRET_KEY=${SECRET_KEY}
      - DATABASE_URL=${DATABASE_URL}
    depends_on:
      - db
      - redis

  db:
    image: postgres:13
    volumes:
      - postgres_data:/var/lib/postgresql/data/
    environment:
      - POSTGRES_DB=attrition_db
      - POSTGRES_USER=${DB_USER}
      - POSTGRES_PASSWORD=${DB_PASSWORD}

  redis:
    image: redis:6-alpine

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - web

volumes:
  postgres_data:
```

## Heroku Deployment

### Prerequisites
- Heroku CLI installed
- Heroku account

### Deployment Steps

1. **Prepare for Heroku**
```bash
# Create Procfile
echo "web: gunicorn --chdir mysite mysite.wsgi:application" > Procfile

# Create runtime.txt
echo "python-3.9.16" > runtime.txt
```

2. **Initialize Heroku app**
```bash
heroku create your-app-name
heroku addons:create heroku-postgresql:hobby-dev
heroku addons:create heroku-redis:hobby-dev
```

3. **Set environment variables**
```bash
heroku config:set DEBUG=False
heroku config:set SECRET_KEY=$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
heroku config:set DJANGO_SETTINGS_MODULE=mysite.settings_enhanced
```

4. **Deploy**
```bash
git add .
git commit -m "Deploy to Heroku"
git push heroku main
```

5. **Run migrations and setup**
```bash
heroku run python mysite/manage.py migrate
heroku run python mysite/manage.py createsuperuser
heroku run python mysite/manage.py load_pakistani_data
heroku run python mysite/manage.py train_model
heroku run python mysite/manage.py collectstatic --noinput
```

### Heroku Configuration

Add these to your Heroku environment:
```bash
heroku config:set ALLOWED_HOSTS=your-app-name.herokuapp.com
heroku config:set SECURE_SSL_REDIRECT=True
heroku config:set SECURE_PROXY_SSL_HEADER=HTTP_X_FORWARDED_PROTO,https
```

## AWS Deployment

### Using AWS Elastic Beanstalk

1. **Install EB CLI**
```bash
pip install awsebcli
```

2. **Initialize EB application**
```bash
eb init -p python-3.9 attrition-predictor
```

3. **Create environment**
```bash
eb create production
```

4. **Configure environment variables**
```bash
eb setenv DEBUG=False
eb setenv SECRET_KEY=your-secret-key
eb setenv DATABASE_URL=your-rds-url
```

5. **Deploy**
```bash
eb deploy
```

### Using AWS ECS (Docker)

1. **Build and push to ECR**
```bash
# Create ECR repository
aws ecr create-repository --repository-name attrition-predictor

# Get login token
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build and tag
docker build -t attrition-predictor .
docker tag attrition-predictor:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/attrition-predictor:latest

# Push
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/attrition-predictor:latest
```

2. **Create ECS task definition**
```json
{
  "family": "attrition-predictor",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "256",
  "memory": "512",
  "executionRoleArn": "arn:aws:iam::<account-id>:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "attrition-predictor",
      "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/attrition-predictor:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "DEBUG",
          "value": "False"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/attrition-predictor",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

## Production Checklist

### Security
- [ ] Set `DEBUG = False`
- [ ] Use strong `SECRET_KEY`
- [ ] Configure `ALLOWED_HOSTS`
- [ ] Enable HTTPS/SSL
- [ ] Set secure cookie flags
- [ ] Configure CSRF protection
- [ ] Set up proper CORS headers
- [ ] Enable security headers (HSTS, etc.)

### Database
- [ ] Use PostgreSQL for production
- [ ] Set up database backups
- [ ] Configure connection pooling
- [ ] Set up read replicas (if needed)
- [ ] Monitor database performance

### Performance
- [ ] Configure caching (Redis/Memcached)
- [ ] Set up CDN for static files
- [ ] Enable gzip compression
- [ ] Configure proper logging
- [ ] Set up monitoring and alerts

### Monitoring
- [ ] Set up application monitoring (Sentry)
- [ ] Configure log aggregation
- [ ] Set up uptime monitoring
- [ ] Configure performance monitoring
- [ ] Set up error alerting

### Backup & Recovery
- [ ] Database backup strategy
- [ ] Media files backup
- [ ] Configuration backup
- [ ] Disaster recovery plan
- [ ] Regular backup testing

## Environment Variables

### Required
```bash
SECRET_KEY=your-secret-key-here
DEBUG=False
DATABASE_URL=postgresql://user:pass@host:port/dbname
```

### Optional
```bash
REDIS_URL=redis://localhost:6379/0
EMAIL_HOST=smtp.gmail.com
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
SENTRY_DSN=your-sentry-dsn
AWS_ACCESS_KEY_ID=your-aws-key
AWS_SECRET_ACCESS_KEY=your-aws-secret
AWS_STORAGE_BUCKET_NAME=your-s3-bucket
```

## Monitoring & Maintenance

### Health Checks
```bash
# Application health
curl -f http://your-domain/dashboard/ || exit 1

# Database health
python manage.py check --database default

# Model health
python manage.py shell -c "from Attrition.ml_pipeline import AttritionPredictor; p = AttritionPredictor(); print('Model OK' if p.is_trained else 'Model Error')"
```

### Regular Maintenance
```bash
# Update dependencies
pip install -r requirements.txt --upgrade

# Run migrations
python manage.py migrate

# Collect static files
python manage.py collectstatic --noinput

# Clear cache
python manage.py shell -c "from django.core.cache import cache; cache.clear()"

# Retrain model (monthly)
python manage.py train_model --force-retrain
```

### Backup Scripts
```bash
#!/bin/bash
# backup.sh

# Database backup
pg_dump $DATABASE_URL > backup_$(date +%Y%m%d_%H%M%S).sql

# Media files backup
tar -czf media_backup_$(date +%Y%m%d_%H%M%S).tar.gz media/

# Upload to S3 (optional)
aws s3 cp backup_*.sql s3://your-backup-bucket/
aws s3 cp media_backup_*.tar.gz s3://your-backup-bucket/
```

### Log Rotation
```bash
# /etc/logrotate.d/attrition-predictor
/app/logs/*.log {
    daily
    missingok
    rotate 52
    compress
    delaycompress
    notifempty
    create 644 appuser appuser
    postrotate
        systemctl reload your-app-service
    endscript
}
```

## Troubleshooting

### Common Issues

1. **Static files not loading**
```bash
python manage.py collectstatic --noinput
# Check STATIC_ROOT and STATIC_URL settings
```

2. **Database connection errors**
```bash
# Check DATABASE_URL format
# Verify database server is running
# Check firewall settings
```

3. **Model prediction errors**
```bash
# Retrain the model
python manage.py train_model --force-retrain

# Check model file permissions
ls -la mysite/Attrition/models/
```

4. **Memory issues**
```bash
# Monitor memory usage
free -h
# Consider increasing server memory
# Optimize model loading
```

### Performance Optimization

1. **Database queries**
```python
# Use select_related and prefetch_related
Employee.objects.select_related('department').all()
```

2. **Caching**
```python
# Cache expensive operations
from django.core.cache import cache
result = cache.get('expensive_operation')
if not result:
    result = expensive_operation()
    cache.set('expensive_operation', result, 3600)
```

3. **Static files**
```bash
# Use CDN for static files
# Enable gzip compression
# Optimize images
```

For more detailed troubleshooting, check the application logs and Django documentation.

## Support

For deployment support:
- Check the [README.md](README.md) for basic setup
- Review [CHANGELOG.md](CHANGELOG.md) for version-specific notes
- Open an issue on GitHub for deployment problems
- Contact the development team for enterprise support

---

**Note**: This deployment guide assumes familiarity with basic DevOps concepts. For production deployments, consider consulting with a DevOps engineer or system administrator.