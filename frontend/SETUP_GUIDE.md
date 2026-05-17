# Frontend HTML - Setup & Troubleshooting Guide

## ✅ Quick Start

### Step 1: Start the Backend
```bash
# Activate virtual environment
venv\Scripts\activate

# Start FastAPI server
uvicorn backend.server:app --reload
```
You should see: `Uvicorn running on http://127.0.0.1:8000`

### Step 2: Start the Frontend Server
Open a new terminal window:
```bash
# Make sure you're in the project root
python serve_frontend.py
```
You should see: `🚀 Frontend server running at http://localhost:8080`

### Step 3: Open the App
Open your browser and go to:
```
http://localhost:8080/index.html
```

---

## 🔍 Debugging

### If expenses don't load:

1. **Test the backend first:**
   - Open: `http://localhost:8080/test.html`
   - This will show if your backend is reachable and working

2. **Enable debug panel:**
   - Click the "🐛 Debug" button in the top-right corner
   - This shows real-time logs of all API calls and errors

3. **Check browser console:**
   - Press `F12` to open Developer Tools
   - Go to the "Console" tab
   - Look for any error messages

---

## ⚠️ Common Issues

### Issue: "Cannot connect to backend"
**Cause:** Backend is not running or not on localhost:8000
**Solution:**
```bash
# Terminal 1: Make sure backend is running
uvicorn backend.server:app --reload

# Terminal 2: Make sure frontend is served via HTTP
python serve_frontend.py
```

### Issue: "No existing expenses found"
**Cause:** Either no data in database for that date, or API is not returning data
**Solution:**
1. Open `http://localhost:8080/test.html` to verify API response
2. Check database has data for the selected date
3. Look at debug log to see actual API response

### Issue: Opening HTML directly (file://) doesn't work
**Cause:** Browser security blocks fetch() from file:// protocol
**Solution:** Use the provided `serve_frontend.py` to serve via HTTP

```bash
python serve_frontend.py
# Then open http://localhost:8080 instead of file:///path/to/index.html
```

### Issue: CORS errors
**Cause:** Frontend and backend are on different origins without proper CORS setup
**Solution:** Backend already has CORS enabled, but verify it's running with the latest server.py

---

## 📁 File Structure

```
frontend_html/
├── index.html       # Main application
├── style.css        # Styling
├── main.js          # Application logic
└── test.html        # Backend connection test
```

---

## 🚀 To Switch Between Frontends

### Use Streamlit (Python-based):
```bash
streamlit run frontend_streamlit/app.py
```

### Use HTML/CSS/JS (Modern web):
```bash
python serve_frontend.py
# Then open http://localhost:8080/index.html
```

---

## 📝 API Endpoints Being Used

All endpoints on `http://localhost:8000`:

- `GET /categories` - Get all expense categories
- `GET /expenses/{date}` - Get expenses for a specific date
- `POST /expenses/{date}` - Add/update expenses for a date
- `POST /analytic/category/` - Get category analytics
- `POST /analytic/month/` - Get monthly analytics

---

## 💡 Tips

1. **Default dates:** The app uses dates from 30 days ago to today
2. **Debug mode:** Click the "🐛 Debug" button to see all API calls and responses
3. **Test page:** Use `test.html` to verify backend connectivity before using the main app
4. **Console logs:** Press F12 to view detailed logs in the browser console

---

## ✅ Verification Checklist

- [ ] Backend running on `http://localhost:8000`
- [ ] Frontend server running on `http://localhost:8080`
- [ ] Opening app via `http://localhost:8080/index.html` (NOT file://)
- [ ] Test page shows "Backend is running and accessible"
- [ ] Categories are loaded in the form
- [ ] Debug panel shows successful API calls
