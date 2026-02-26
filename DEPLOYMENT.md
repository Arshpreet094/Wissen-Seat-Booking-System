# Production Deployment Guide

## Pre-Deployment Checklist

- [ ] All dependencies installed
- [ ] Database initialized
- [ ] Environment variables configured
- [ ] HTTPS certificates prepared
- [ ] Backup systems in place
- [ ] Monitoring configured
- [ ] Security testing completed

## Deployment Steps

### 1. Server Setup

```bash
# Update system
sudo apt-get update && sudo apt-get upgrade -y

# Install required packages
sudo apt-get install -y python3 python3-pip python3-venv python3-dev
sudo apt-get install -y nginx supervisor postgresql postgresql-contrib
```

### 2. Application Setup

```bash
# Clone repository
git clone <repo-url> /home/wissen/seating
cd /home/wissen/seating

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn psycopg2-binary
```

### 3. Database Configuration

```bash
# Create PostgreSQL database
sudo -u postgres createdb seating_db
sudo -u postgres createuser seating_user -P

# Grant privileges
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE seating_db TO seating_user;"

# Update .env file
DATABASE_URL=postgresql://seating_user:password@localhost/seating_db
```

### 4. Environment Configuration

Create/update `.env` file:

```bash
FLASK_APP=run.py
FLASK_ENV=production
SECRET_KEY=<generate-strong-secret-key>
DATABASE_URL=postgresql://seating_user:password@localhost/seating_db
```

Generate secret key:

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

### 5. Service Configuration

Create `/etc/supervisor/conf.d/seating.conf`:

```ini
[program:seating]
directory=/home/wissen/seating
command=/home/wissen/seating/venv/bin/gunicorn --workers 4 --bind 127.0.0.1:8000 run:app
user=www-data
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/seating.log
```

Enable service:

```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start seating
```

### 6. Nginx Configuration

Create `/etc/nginx/sites-available/seating`:

```nginx
server {
    listen 80;
    server_name seating.wissen.com;

    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name seating.wissen.com;

    # SSL certificates
    ssl_certificate /etc/letsencrypt/live/seating.wissen.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/seating.wissen.com/privkey.pem;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Proxy settings
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Static files
    location /static/ {
        alias /home/wissen/seating/app/static/;
        expires 30d;
    }
}
```

Enable site:

```bash
sudo ln -s /etc/nginx/sites-available/seating /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 7. SSL Certificate Setup

Using Let's Encrypt:

```bash
sudo apt-get install -y certbot python3-certbot-nginx
sudo certbot certonly --nginx -d seating.wissen.com
```

### 8. Database Initialization

```bash
source venv/bin/activate
python3 init_db.py
```

## Production Settings

Update `config.py`:

```python
class ProductionConfig(Config):
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Strict'
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
```

## Monitoring

### Logs

Monitor application logs:

```bash
tail -f /var/log/seating.log
```

### Health Check

Create a monitoring endpoint:

```python
@app.route('/health')
def health_check():
    return {'status': 'healthy'}, 200
```

### Database Backup

Daily backup script:

```bash
#!/bin/bash
BACKUP_DIR="/backups/seating"
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump seating_db | gzip > $BACKUP_DIR/seating_$DATE.sql.gz
```

Schedule with cron:

```bash
0 2 * * * /home/wissen/seating/backup.sh
```

## Scaling

### Load Balancing

Configure Nginx upstream:

```nginx
upstream seating_app {
    server 127.0.0.1:8000;
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
}
```

Run multiple Gunicorn instances on different ports.

### Caching

Implement Redis caching:

```bash
pip install redis flask-caching
```

## Security Hardening

1. **Firewall**

   ```bash
   sudo ufw enable
   sudo ufw allow 22/tcp
   sudo ufw allow 80/tcp
   sudo ufw allow 443/tcp
   ```

2. **Fail2Ban**

   ```bash
   sudo apt-get install fail2ban
   ```

3. **Regular Updates**
   ```bash
   sudo apt-get update
   sudo apt-get upgrade
   pip install --upgrade pip packages
   ```

## Rollback Procedure

```bash
# Check service status
sudo supervisorctl status seating

# Stop service
sudo supervisorctl stop seating

# Revert to previous version
cd /home/wissen/seating
git revert HEAD

# Restart service
sudo supervisorctl start seating
```

## Performance Optimization

1. Enable compression in Nginx
2. Use CDN for static files
3. Implement database query optimization
4. Enable browser caching headers
5. Monitor and optimize slow queries

## Disaster Recovery

1. Automated daily backups to external storage
2. Database replication to standby server
3. Documented recovery procedures
4. Regular recovery drills

## Support Contact

For deployment issues:

- DevOps Team: devops@wissen.com
- On-Call: +1-XXX-XXX-XXXX

---

Last Updated: February 2026
