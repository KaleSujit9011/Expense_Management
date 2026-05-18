import secrets
from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from datetime import date
from typing import List, Optional
from pydantic import BaseModel
from . import db_helper

app = FastAPI()
ACTIVE_SESSIONS = {}

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (for development)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Updated: Expense model now uses category_id (int) instead of category (str)
class Expense(BaseModel):
    amount: float
    category_id: int  # Changed from category: str
    notes: str


# New: Model for categories
class Category(BaseModel):
    category_id: int
    name: str


class DateRange(BaseModel):
    start_date: date
    end_date: date


class AuthSignup(BaseModel):
    name: str
    email: str
    password: str


class AuthLogin(BaseModel):
    email: str
    password: str


class AuthResponse(BaseModel):
    token: str
    user: dict


def require_current_user(authorization: Optional[str] = Header(default=None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    token = authorization.replace("Bearer ", "", 1).strip()
    user = ACTIVE_SESSIONS.get(token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session"
        )
    return user


@app.post("/auth/signup", response_model=AuthResponse)
async def signup(payload: AuthSignup):
    try:
        user = db_helper.create_user(payload.name, payload.email, payload.password)
        token = secrets.token_urlsafe(32)
        ACTIVE_SESSIONS[token] = user
        return {"token": token, "user": user}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating account: {str(e)}")


@app.post("/auth/login", response_model=AuthResponse)
async def login(payload: AuthLogin):
    try:
        user = db_helper.verify_user(payload.email, payload.password)
        if not user:
            raise HTTPException(status_code=401, detail="Invalid email or password")

        token = secrets.token_urlsafe(32)
        ACTIVE_SESSIONS[token] = user
        return {"token": token, "user": user}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error signing in: {str(e)}")


@app.get("/auth/me")
async def me(current_user: dict = Depends(require_current_user)):
    return current_user


@app.post("/auth/logout")
async def logout(authorization: Optional[str] = Header(default=None)):
    if authorization and authorization.startswith("Bearer "):
        token = authorization.replace("Bearer ", "", 1).strip()
        ACTIVE_SESSIONS.pop(token, None)
    return {"message": "Signed out successfully"}


# New: Endpoint to fetch categories for frontend dropdowns
@app.get("/categories", response_model=List[Category])
async def get_categories(current_user: dict = Depends(require_current_user)):
    try:
        categories = db_helper.get_categories()
        return categories
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching categories: {str(e)}")


# Updated: Get expenses for a date, now includes category names via JOIN
@app.get("/expenses/{expense_date}", response_model=List[dict])  # Adjusted response model for joined data
async def get_expenses(expense_date: str, current_user: dict = Depends(require_current_user)):
    try:
        expenses = db_helper.fetch_expenses_for_date(expense_date)
        return expenses
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching expenses: {str(e)}")


# Updated: Add/update expenses, now uses category_id
@app.post("/expenses/{expense_date}")
def add_or_update(
    expense_date: date,
    expenses: List[Expense],
    current_user: dict = Depends(require_current_user)
):
    try:
        db_helper.delete_expenses_for_date(expense_date)  # Deletes by date (as before)
        for expense in expenses:
            db_helper.insert_expense(expense_date, expense.amount, expense.category_id,
                                     expense.notes)  # Passes category_id
        return {"message": "Expenses updated successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating expenses: {str(e)}")


# Updated: Analytics by category (uses updated db_helper with JOIN)
@app.post("/analytic/category/")
def get_analytics_category(date_range: DateRange, current_user: dict = Depends(require_current_user)):
    try:
        data = db_helper.fetch_expense_summary_categories(date_range.start_date, date_range.end_date)
        if not data:
            raise HTTPException(status_code=404, detail="No data found for the given date range")

        total = sum([row['total'] for row in data])
        breakdown = {}
        for row in data:
            percentage = (row['total'] * 100 / total) if total != 0 else 0
            breakdown[row['category']] = {  # 'category' is now the name from JOIN
                'total': row['total'],
                "percentage": percentage
            }
        return breakdown
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving category analytics: {str(e)}")


# Updated: Analytics by month (minor updates for column names)
@app.post("/analytic/month/")
def get_analytics_month(date_range: DateRange, current_user: dict = Depends(require_current_user)):
    try:
        data = db_helper.fetch_expense_summary_months(date_range.start_date, date_range.end_date)
        if not data:
            raise HTTPException(status_code=404, detail="No data found for the given date range")

        results = []
        for row in data:
            results.append({
                "month": row["month"],
                "total": row["total"]
            })
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving month analytics: {str(e)}")
