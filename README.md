#  Expense Management System - ExpenseFlow

![Project Banner](images/banner.png)

An efficient and modern **Expense Management System** designed with a responsive **Streamlit** frontend and a robust **FastAPI** backend. This project helps users track and analyze expenses seamlessly through a clean web interface backed by fast, scalable APIs.

---

##  Features

-  **Manage Expenses**: Add, edit, and delete expense entries with ease.
-  **Visual Analytics**: Visualize spending patterns through interactive charts (by categories and months).
-  **Smart Filtering**: Filter expenses by category, date, or amount for better insights.
-  **High Performance**: Powered by **FastAPI** for lightning-fast API responses.
-  **Persistent Storage**: Uses **MySQL** for reliable and structured data management.

---

##  Dashboard Preview


|  **Manage Expenses** |
| :---: |
| ![Add and Update](images/Add_and_Update.png) |

| **Monthly Trends** | **Category Analytics** |
| :---: | :---: |
| ![Analytics by Months](images/Analytics_by_months.png)  | ![Analytics by Categories](images/Analytics_by_categories.png) |

---

##  Tech Stack

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Frontend** | Streamlit | Interactive web dashboard for visualization |
| **Backend** | FastAPI | High-performance Python web framework |
| **Database** | MySQL | Relational database for persistent storage |
| **Analysis** | Pandas | Data manipulation and analysis |
| **Server** | Uvicorn | ASGI server for FastAPI |

---

##  Project Structure

```text
Expense_Management/
├── backend/                   # FastAPI Backend
│   ├── db_helper.py           # Database operations
│   ├── logging_setup.py       # Logger configuration
│   └── server.py              # API Endpoints
├── frontend/                  # Streamlit Frontend
│   ├── app.py                 # Main entry point
│   ├── add_update.py          # Form for managing expenses
│   ├── analytics_by_categories.py  # Category-wise analysis
│   └── analytics_by_month.py       # Monthly trend analysis
├── database/                  # SQL scripts
│   └── expense_db_creation.sql # Database schema
├── tests/                     # Unit and Integration tests
├── Requirements.txt           # Python dependencies
└── README.md                  # Project documentation
```

---

##  Getting Started

### Prerequisites

- **Python 3.9+**
- **MySQL Server**
- `pip` (Python package installer)

### 1. Clone the Repository

```bash
git clone https://github.com/KaleSujit9011/Expense_Management.git
cd Expense_Management
```

### 2. Setup Virtual Environment

```bash
python -m venv venv
# Activate on Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r Requirements.txt
```

### 4. Database Configuration

1. Open your MySQL client.
2. Execute the script found in `database/expense_db_creation.sql` to set up the database and tables.
3. (Optional) Update database credentials in `backend/db_helper.py` if different from default.

---

##  Usage

### Start the Backend Server

```bash
uvicorn backend.server:app --reload
```

### Start the Frontend Dashboard

```bash
streamlit run frontend/app.py
```

---

##  Running Tests

```bash
pytest tests/
```

---

##  Contributing

Contributions are welcome! Feel free to open an issue or submit a pull request.