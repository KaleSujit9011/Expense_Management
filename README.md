
#  Expense Management System 

An efficient and modern **Expense Management System** designed with a responsive **Streamlit** frontend and a robust **FastAPI** backend. This project helps users track and analyze expenses seamlessly through a clean web interface backed by fast, scalable APIs.

---

##  Features

-  Add, edit, and delete expense entries
-  Visualize spending patterns through charts
-  Filter expenses by category, date, or amount
-  RESTful API for integration with other services
-  Secure backend with FastAPI
  
## Analytics Modules
- analytics_by_categories.py: Bar chart of expenses by category
- analytics_by_month.py: Line chart of monthly trends
---

##  Tech Stack 

| Component | Technology        |
|----------:|-----------------  |
| Frontend  | Streamlit         |
| Backend   | FastAPI & logging |
| Database  | MYSQL             |
| Language  | Python            |

---
  Project Structure
Expense_Management/main/
├── database/                  
├── frontend/                  
│   ├── app.py                 
│   ├── add_update.py          
│   ├── analytics_by_categories.py  
│   └── analytics_by_month.py       
├── backend/                 
│   ├── db_helper.py           
│   ├── logging_setup.py       
│   └── server.py              
├── tests/
│   ├── backend/
│   │   └── conftest.py        
├── Requirements.txt           
└── README.md                  
---


## 🧑‍💻 Getting Started

### ✅ Prerequisites

- Python 3.9+
- MySQL Server or MySQL Workbench
- `pip` (Python package installer)

---

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/KaleSujit9011/Expense_Management.git

```
### 2. Virtual Environment Setup
```bash
python -m venv venv
source venv/bin/activate   # Unix/macOS
venv\Scripts\activate      # Windows
```
### 2.  Navigating to projrct Folder
```bash
cd Expense_Management/main
```
### 3. Install Dependencies
-  Start Backend (FastAPI)
```bash
pip install -r Requirements.txt
```
###   Usage Section Backend
```bash
uvicorn backend.server:app --reload
```
###  Usage Section Frontend
-  Start Frontend (Streamlit)
```bash
streamlit frontend.run .\app.py 
```
### Database setup
- Ensure MySQL is running
- Create a database named expenses_db
- Update credentials in db_helper.py 
```mysql
CREATE DATABASE expenses_db;
```
