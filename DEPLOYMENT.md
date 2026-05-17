# 🚀 Deployment Guide - ExpenseFlow

This guide covers deploying ExpenseFlow to production environments.

## Prerequisites

- Python 3.9+
- MySQL Server 8.0+
- Node.js/npm (optional, for build tools)
- A server/hosting platform

## Deployment Options

## Option 1: Local Server (Development/Small Scale)

### Setup

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_REPO/Expense_Management.git
cd Expense_Management

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# 3. Install dependencies
pip install -r Requirements.txt

# 4. Setup database
mysql -u root -p < database/expense_db_creation.sql
python migrate_database.py
```

### Running

**Terminal 1 - Backend:**
```bash
uvicorn backend.server:app --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend (HTML):**
```bash
python serve_frontend.py
```

**Terminal 3 - Frontend (Streamlit):**
```bash
streamlit run frontend_streamlit/app.py
```

---

## Option 2: Docker Deployment

### Create Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY Requirements.txt .
RUN pip install --no-cache-dir -r Requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "backend.server:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Compose

```yaml
version: '3.8'

services:
  mysql:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: password
      MYSQL_DATABASE: expense_manager
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql
      - ./database/expense_db_creation.sql:/docker-entrypoint-initdb.d/init.sql

  backend:
    build: .
    ports:
      - "8000:8000"
    environment:
      DB_HOST: mysql
    depends_on:
      - mysql

  frontend:
    image: node:16
    working_dir: /app
    ports:
      - "8080:8080"
    volumes:
      - ./frontend_html:/app
    command: python -m http.server 8080

volumes:
  mysql_data:
```

Run:
```bash
docker-compose up -d
```

---

## Option 3: Cloud Deployment (Heroku/Railway/Render)

### Railway.app

1. **Connect GitHub repo** to Railway
2. **Set environment variables:**
   - `DATABASE_URL`: MySQL connection string
   - `BACKEND_URL`: Public backend URL

3. **Deploy:**
   ```bash
   railway up
   ```

### Heroku

1. **Install Heroku CLI**
2. **Create Procfile:**
   ```
   web: uvicorn backend.server:app --host 0.0.0.0 --port $PORT
   ```

3. **Deploy:**
   ```bash
   heroku create your-app-name
   git push heroku main
   ```

---

## Configuration for Production

### Backend (server.py)

Update for production:
```python
# Disable debug mode
app.debug = False

# Update CORS for your frontend domain
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Database Connection

Update `db_helper.py`:
```python
connection = mysql.connector.connect(
    host=os.getenv("DB_HOST", "localhost"),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", "password"),
    database="expense_manager"
)
```

### Frontend Configuration

Update `main.js`:
```javascript
const API_URL = "https://api.yourdomain.com";
```

---

## Security Checklist

- [ ] Database credentials in environment variables
- [ ] HTTPS enabled
- [ ] CORS configured for specific domains
- [ ] API authentication/authorization implemented
- [ ] Sensitive data not logged
- [ ] Dependencies kept up to date
- [ ] Error messages don't expose system details
- [ ] Rate limiting configured
- [ ] Database backups scheduled
- [ ] Monitoring and alerting set up

---

## Monitoring & Maintenance

### Logging

- Use application logging for errors
- Set up centralized log aggregation
- Monitor API response times

### Backups

```bash
# MySQL backup
mysqldump -u root -p expense_manager > backup_$(date +%Y%m%d).sql
```

### Updates

```bash
# Update dependencies
pip install --upgrade -r Requirements.txt

# Update database schema
python migrate_database.py
```

---

## Troubleshooting

### 500 Errors
- Check database connection
- Verify environment variables
- Review application logs

### Slow Performance
- Check database indexes
- Enable caching
- Optimize API queries
- Use CDN for static files

### CORS Issues
- Verify frontend origin in CORS config
- Check CORS middleware order
- Browser console for specific errors

---

## Support

For issues:
- Check GitHub Issues
- Review logs
- Test locally first
- Create detailed bug report

---

Last Updated: 2024
