from fastapi import FastAPI, HTTPException  # Fixed import
from fastapi.middleware.cors import CORSMiddleware
from datetime import date
from typing import List
from pydantic import BaseModel
from . import db_helper

app = FastAPI()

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


# New: Endpoint to fetch categories for frontend dropdowns
@app.get("/categories", response_model=List[Category])
async def get_categories():
    try:
        categories = db_helper.get_categories()
        return categories
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching categories: {str(e)}")


# Updated: Get expenses for a date, now includes category names via JOIN
@app.get("/expenses/{expense_date}", response_model=List[dict])  # Adjusted response model for joined data
async def get_expenses(expense_date: str):
    try:
        expenses = db_helper.fetch_expenses_for_date(expense_date)
        return expenses
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching expenses: {str(e)}")


# Updated: Add/update expenses, now uses category_id
@app.post("/expenses/{expense_date}")
def add_or_update(expense_date: date, expenses: List[Expense]):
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
def get_analytics_category(date_range: DateRange):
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
def get_analytics_month(date_range: DateRange):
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