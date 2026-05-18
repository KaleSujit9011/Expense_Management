// Configuration
const API_URL = "http://127.0.0.1:8001";

// State
let categories = [];
let categoryChart = null;
let monthChart = null;
let authToken = localStorage.getItem('expense_auth_token');
let currentUser = JSON.parse(localStorage.getItem('expense_auth_user') || 'null');
let currentAuthMode = 'login';
let appInitialized = false;

// Debug log function
function debugLog(message, data = null) {
    console.log(`[ExpenseApp] ${message}`, data || '');
    // Also try to show in a debug panel if it exists
    const debugPanel = document.getElementById('debugPanel');
    if (debugPanel) {
        const entry = document.createElement('div');
        entry.style.cssText = 'padding: 5px; border-bottom: 1px solid #eee; font-size: 12px; font-family: monospace;';
        entry.textContent = `${new Date().toLocaleTimeString()}: ${message}`;
        if (data) entry.textContent += ` - ${JSON.stringify(data).substring(0, 100)}`;
        debugPanel.appendChild(entry);
        debugPanel.scrollTop = debugPanel.scrollHeight;
    }
}

// ============================================================================
// Tab Navigation
// ============================================================================

document.querySelectorAll('.tab-btn').forEach(button => {
    button.addEventListener('click', () => {
        const tabName = button.dataset.tab;
        switchTab(tabName);
    });
});

function switchTab(tabName) {
    // Remove active from all tabs and contents
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));

    // Add active to selected
    document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
    document.getElementById(tabName).classList.add('active');
}

// ============================================================================
// Initialize on Page Load
// ============================================================================

document.addEventListener('DOMContentLoaded', async () => {
    debugLog('Page loaded, initializing app...');
    setupAuth();
    setupThemeToggle();
    setupDebugControls();

    if (authToken) {
        try {
            currentUser = await fetchFromAPI('/auth/me');
            saveAuth(authToken, currentUser);
            await startAuthenticatedApp();
        } catch (error) {
            debugLog('Stored session is not valid:', error.message);
            clearAuth();
            showAuthView();
        }
    } else {
        showAuthView();
    }
});

// ============================================================================
// Authentication
// ============================================================================

function setupAuth() {
    document.getElementById('loginModeBtn').addEventListener('click', () => setAuthMode('login'));
    document.getElementById('signupModeBtn').addEventListener('click', () => setAuthMode('signup'));
    document.getElementById('authForm').addEventListener('submit', handleAuthSubmit);
    document.getElementById('logoutBtn').addEventListener('click', handleLogout);
}

function setAuthMode(mode) {
    currentAuthMode = mode;
    const isSignup = mode === 'signup';

    document.getElementById('loginModeBtn').classList.toggle('active', !isSignup);
    document.getElementById('signupModeBtn').classList.toggle('active', isSignup);
    document.getElementById('loginModeBtn').setAttribute('aria-selected', String(!isSignup));
    document.getElementById('signupModeBtn').setAttribute('aria-selected', String(isSignup));
    document.getElementById('nameField').classList.toggle('hidden', !isSignup);
    document.getElementById('authName').required = isSignup;
    document.getElementById('authPassword').autocomplete = isSignup ? 'new-password' : 'current-password';
    document.getElementById('authSubmitBtn').textContent = isSignup ? 'Create account' : 'Login';
    hideMessage('authMessage');
}

async function handleAuthSubmit(event) {
    event.preventDefault();

    const submitBtn = document.getElementById('authSubmitBtn');
    const name = document.getElementById('authName').value.trim();
    const email = document.getElementById('authEmail').value.trim();
    const password = document.getElementById('authPassword').value;
    const endpoint = currentAuthMode === 'signup' ? '/auth/signup' : '/auth/login';
    const payload = currentAuthMode === 'signup' ? { name, email, password } : { email, password };

    submitBtn.disabled = true;
    submitBtn.textContent = currentAuthMode === 'signup' ? 'Creating...' : 'Signing in...';
    hideMessage('authMessage');

    try {
        const result = await fetchFromAPI(endpoint, {
            method: 'POST',
            body: JSON.stringify(payload)
        });

        saveAuth(result.token, result.user);
        document.getElementById('authForm').reset();
        await startAuthenticatedApp();
    } catch (error) {
        showMessage('authMessage', error.message, 'error');
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = currentAuthMode === 'signup' ? 'Create account' : 'Login';
    }
}

async function startAuthenticatedApp() {
    document.getElementById('authView').classList.add('hidden');
    document.getElementById('appView').classList.remove('hidden');
    document.getElementById('userGreeting').textContent = currentUser ? `Signed in as ${currentUser.name}` : '';

    if (!appInitialized) {
        await loadCategories();
        setupAddUpdateTab();
        setupAnalyticsTabs();
        setDefaultDates();
        appInitialized = true;
    } else {
        await loadCategories();
        await loadExistingExpenses();
    }
}

function showAuthView() {
    document.getElementById('authView').classList.remove('hidden');
    document.getElementById('appView').classList.add('hidden');
    setAuthMode('login');
}

function saveAuth(token, user) {
    authToken = token;
    currentUser = user;
    localStorage.setItem('expense_auth_token', token);
    localStorage.setItem('expense_auth_user', JSON.stringify(user));
}

function clearAuth() {
    authToken = null;
    currentUser = null;
    localStorage.removeItem('expense_auth_token');
    localStorage.removeItem('expense_auth_user');
}

async function handleLogout() {
    try {
        await fetchFromAPI('/auth/logout', { method: 'POST' });
    } catch (error) {
        debugLog('Logout request failed:', error.message);
    }

    clearAuth();
    showAuthView();
}

function setDefaultDates() {
    const today = new Date().toISOString().split('T')[0];
    const thirtyDaysAgo = new Date(Date.now() - 30 * 24 * 60 * 60 * 1000).toISOString().split('T')[0];
    
    document.getElementById('categoryStartDate').value = thirtyDaysAgo;
    document.getElementById('categoryEndDate').value = today;
    document.getElementById('monthStartDate').value = thirtyDaysAgo;
    document.getElementById('monthEndDate').value = today;
}

// ============================================================================
// Header Controls
// ============================================================================

function setupThemeToggle() {
    const savedTheme = localStorage.getItem('expense_theme') || 'light';
    applyTheme(savedTheme);

    document.getElementById('themeToggle').addEventListener('click', () => {
        const nextTheme = document.body.classList.contains('dark') ? 'light' : 'dark';
        applyTheme(nextTheme);
    });
}

function applyTheme(theme) {
    const isDark = theme === 'dark';
    document.body.classList.toggle('dark', isDark);
    document.getElementById('themeToggle').setAttribute('aria-pressed', String(isDark));
    document.getElementById('themeToggleLabel').textContent = isDark ? 'Dark' : 'Light';
    localStorage.setItem('expense_theme', theme);
}

function setupDebugControls() {
    document.getElementById('debugToggle').addEventListener('click', () => {
        const panel = document.getElementById('debugPanel');
        panel.style.display = panel.style.display === 'none' ? 'block' : 'none';
    });

    document.getElementById('clearDebugBtn').addEventListener('click', () => {
        document.querySelectorAll('#debugPanel > div:not(:first-child)').forEach(entry => entry.remove());
    });
}

// ============================================================================
// Utility Functions
// ============================================================================

function showMessage(elementId, message, type) {
    const messageEl = document.getElementById(elementId);
    messageEl.textContent = message;
    messageEl.className = `message show ${type}`;
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        messageEl.classList.remove('show');
    }, 5000);
}

function hideMessage(elementId) {
    const messageEl = document.getElementById(elementId);
    messageEl.classList.remove('show');
}

async function fetchFromAPI(endpoint, options = {}) {
    try {
        debugLog(`Fetching: ${endpoint}`);
        const headers = {
            'Content-Type': 'application/json',
            ...(authToken ? { 'Authorization': `Bearer ${authToken}` } : {}),
            ...(options.headers || {})
        };

        const response = await fetch(`${API_URL}${endpoint}`, {
            ...options,
            headers
        });

        debugLog(`Response status: ${response.status} for ${endpoint}`);

        if (!response.ok) {
            let errorMessage = `HTTP ${response.status}`;
            try {
                const errorData = await response.json();
                errorMessage = errorData.detail || errorMessage;
            } catch (e) {
                // Response wasn't JSON
                errorMessage = `${response.status} ${response.statusText}`;
            }
            if (response.status === 401 && !endpoint.startsWith('/auth/login')) {
                clearAuth();
                showAuthView();
            }
            throw new Error(errorMessage);
        }

        // Handle empty responses
        if (response.status === 204) {
            return null;
        }

        const text = await response.text();
        if (!text) {
            return null;
        }
        
        const data = JSON.parse(text);
        debugLog(`Data received from ${endpoint}:`, data);
        return data;
    } catch (error) {
        console.error('API Error:', error);
        debugLog('API ERROR:', error.message);
        // Check if backend is unreachable
        if (error instanceof TypeError && error.message.includes('Failed to fetch')) {
            throw new Error('Cannot connect to backend. Is it running on http://127.0.0.1:8000?');
        }
        throw error;
    }
}

// ============================================================================
// Load Categories
// ============================================================================

async function loadCategories() {
    try {
        debugLog('Loading categories from API...');
        categories = await fetchFromAPI('/categories');
        debugLog('Categories loaded successfully', categories);
        updateCategorySelects();
    } catch (error) {
        console.error('Failed to load categories:', error);
        debugLog('ERROR loading categories:', error.message);
        showMessage('message', `Failed to load categories: ${error.message}`, 'error');
    }
}

function updateCategorySelects() {
    const selects = document.querySelectorAll('.category-select');
    selects.forEach(select => {
        const currentValue = select.value;
        select.innerHTML = '<option value="">Select a category</option>';
        categories.forEach(cat => {
            const option = document.createElement('option');
            option.value = cat.category_id;
            option.textContent = cat.name;
            select.appendChild(option);
        });
        if (currentValue) select.value = currentValue;
        select.disabled = false;
    });
}

// ============================================================================
// Add/Update Tab
// ============================================================================

function setupAddUpdateTab() {
    const dateInput = document.getElementById('expenseDate');
    const form = document.getElementById('expenseForm');
    const addBtn = document.getElementById('addExpenseBtn');

    // Load expenses when date changes
    dateInput.addEventListener('change', () => {
        loadExistingExpenses();
    });

    // Load expenses initially
    loadExistingExpenses();

    // Add expense row button
    addBtn.addEventListener('click', (e) => {
        e.preventDefault();
        addExpenseRow();
    });

    // Form submit
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        await submitExpenses();
    });
}

async function loadExistingExpenses() {
    const dateInput = document.getElementById('expenseDate');
    const existingContainer = document.getElementById('existingExpenses');
    const tbody = document.getElementById('existingExpensesBody');
    const messageEl = document.getElementById('message');

    hideMessage('message');
    tbody.innerHTML = '';

    try {
        const date = dateInput.value;
        debugLog(`Loading expenses for date: ${date}`);
        
        const expenses = await fetchFromAPI(`/expenses/${date}`);
        debugLog('Expenses received:', expenses);

        if (expenses && Array.isArray(expenses) && expenses.length > 0) {
            expenses.forEach(exp => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>Rs. ${parseFloat(exp.amount).toFixed(2)}</td>
                    <td>${exp.category || 'Unknown'}</td>
                    <td>${exp.description || exp.notes || ''}</td>
                `;
                tbody.appendChild(row);
            });
            existingContainer.classList.remove('hidden');
        } else {
            existingContainer.classList.add('hidden');
            showMessage('message', ' No existing expenses found for this date.', 'warning');
        }
    } catch (error) {
        console.error('Error loading expenses:', error);        debugLog('Error loading expenses:', error.message);        existingContainer.classList.add('hidden');
        showMessage('message', ` Failed to load expenses: ${error.message}`, 'error');
    }
}

function addExpenseRow() {
    const container = document.getElementById('expensesContainer');
    const row = document.createElement('div');
    row.className = 'expense-row';
    row.innerHTML = `
        <input type="number" class="amount-input" placeholder="Amount" min="0" step="0.01">
        <select class="category-select" disabled>
            <option value="">Select a category</option>
        </select>
        <input type="text" class="notes-input" placeholder="Notes">
        <button type="button" class="btn-remove" onclick="removeExpenseRow(this)">Remove</button>
    `;
    container.appendChild(row);

    // Update the category select with current options
    const select = row.querySelector('.category-select');
    categories.forEach(cat => {
        const option = document.createElement('option');
        option.value = cat.category_id;
        option.textContent = cat.name;
        select.appendChild(option);
    });
    select.disabled = false;
}

function removeExpenseRow(button) {
    button.parentElement.remove();
}

async function submitExpenses() {
    const dateInput = document.getElementById('expenseDate');
    const rows = document.querySelectorAll('.expense-row');
    const messageEl = document.getElementById('message');

    hideMessage('message');

    // Collect expenses
    const expenses = [];
    rows.forEach(row => {
        const amount = parseFloat(row.querySelector('.amount-input').value) || 0;
        const categoryId = parseInt(row.querySelector('.category-select').value) || 0;
        const notes = row.querySelector('.notes-input').value.trim();

        if (amount > 0 && categoryId > 0) {
            expenses.push({
                amount,
                category_id: categoryId,
                notes
            });
        }
    });

    if (expenses.length === 0) {
        showMessage('message', ' Please enter at least one valid expense.', 'warning');
        return;
    }

    try {
        const date = dateInput.value;
        const result = await fetchFromAPI(`/expenses/${date}`, {
            method: 'POST',
            body: JSON.stringify(expenses)
        });

        showMessage('message', ' Expenses updated successfully.', 'success');

        // Clear form and reload
        document.getElementById('expenseForm').reset();
        
        // Reset to 2 rows
        const container = document.getElementById('expensesContainer');
        container.innerHTML = `
            <div class="expense-row">
                <input type="number" class="amount-input" placeholder="Amount" min="0" step="0.01">
                <select class="category-select" disabled>
                    <option value="">Select a category</option>
                </select>
                <input type="text" class="notes-input" placeholder="Notes">
                <button type="button" class="btn-remove" onclick="removeExpenseRow(this)">Remove</button>
            </div>
        `;

        // Update the category selects
        updateCategorySelects();

        // Reload existing expenses
        setTimeout(() => loadExistingExpenses(), 500);
    } catch (error) {
        showMessage('message', ` Failed to submit expenses: ${error.message}`, 'error');
    }
}

// ============================================================================
// Analytics Tabs Setup
// ============================================================================

function setupAnalyticsTabs() {
    // Category Analytics
    document.getElementById('getCategoryAnalyticsBtn').addEventListener('click', () => {
        fetchCategoryAnalytics();
    });

    // Month Analytics
    document.getElementById('getMonthAnalyticsBtn').addEventListener('click', () => {
        fetchMonthAnalytics();
    });
}

// ============================================================================
// Category Analytics
// ============================================================================

async function fetchCategoryAnalytics() {
    const startDate = document.getElementById('categoryStartDate').value;
    const endDate = document.getElementById('categoryEndDate').value;
    const spinner = document.getElementById('categorySpinner');
    const container = document.getElementById('categoryAnalyticsContainer');
    const messageEl = document.getElementById('categoryMessage');

    hideMessage('categoryMessage');
    spinner.classList.add('show');
    container.classList.add('hidden');

    try {
        const payload = {
            start_date: startDate,
            end_date: endDate
        };

        const data = await fetchFromAPI('/analytic/category/', {
            method: 'POST',
            body: JSON.stringify(payload)
        });

        spinner.classList.remove('show');

        if (!data || Object.keys(data).length === 0) {
            showMessage('categoryMessage', ' No expense data found for the selected date range.', 'warning');
            return;
        }

        // Prepare data for table and chart
        const categories = [];
        const totals = [];
        const percentages = [];

        for (const [category, values] of Object.entries(data)) {
            categories.push(category);
            totals.push(values.total);
            percentages.push(values.percentage);
        }

        // Update table
        updateCategoryTable(categories, totals, percentages);

        // Update chart
        updateCategoryChart(categories, percentages);

        // Show container
        container.classList.remove('hidden');
    } catch (error) {
        spinner.classList.remove('show');
        showMessage('categoryMessage', ` Error: ${error.message}`, 'error');
    }
}

function updateCategoryTable(categories, totals, percentages) {
    const tbody = document.getElementById('categoryTableBody');
    tbody.innerHTML = '';

    categories.forEach((cat, index) => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${cat}</td>
            <td>Rs. ${totals[index].toFixed(2)}</td>
            <td>${percentages[index].toFixed(2)}%</td>
        `;
        tbody.appendChild(row);
    });
}

function updateCategoryChart(categories, percentages) {
    const ctx = document.getElementById('categoryChart').getContext('2d');

    if (categoryChart) {
        categoryChart.destroy();
    }

    categoryChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: categories,
            datasets: [{
                label: 'Percentage (%)',
                data: percentages,
                backgroundColor: 'rgba(59, 130, 246, 0.7)',
                borderColor: 'rgba(59, 130, 246, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100
                }
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                }
            }
        }
    });
}

// ============================================================================
// Month Analytics
// ============================================================================

async function fetchMonthAnalytics() {
    const startDate = document.getElementById('monthStartDate').value;
    const endDate = document.getElementById('monthEndDate').value;
    const spinner = document.getElementById('monthSpinner');
    const container = document.getElementById('monthAnalyticsContainer');
    const messageEl = document.getElementById('monthMessage');

    hideMessage('monthMessage');
    spinner.classList.add('show');
    container.classList.add('hidden');

    try {
        const payload = {
            start_date: startDate,
            end_date: endDate
        };

        const data = await fetchFromAPI('/analytic/month/', {
            method: 'POST',
            body: JSON.stringify(payload)
        });

        spinner.classList.remove('show');

        if (!data || data.length === 0) {
            showMessage('monthMessage', ' No data returned from API.', 'warning');
            return;
        }

        // Filter and prepare data
        const results = [];
        data.forEach(row => {
            if (row.month && typeof row.total === 'number') {
                results.push({
                    month: row.month,
                    total: row.total
                });
            }
        });

        if (results.length === 0) {
            showMessage('monthMessage', ' No valid data entries found.', 'warning');
            return;
        }

        // Sort by month
        results.sort((a, b) => a.month.localeCompare(b.month));

        // Extract months and totals
        const months = results.map(r => r.month);
        const totals = results.map(r => r.total);

        // Update table
        updateMonthTable(months, totals);

        // Update chart
        updateMonthChart(months, totals);

        // Show container
        container.classList.remove('hidden');
    } catch (error) {
        spinner.classList.remove('show');
        showMessage('monthMessage', ` Failed to fetch data. ${error.message}`, 'error');
    }
}

function updateMonthTable(months, totals) {
    const tbody = document.getElementById('monthTableBody');
    tbody.innerHTML = '';

    months.forEach((month, index) => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${month}</td>
            <td>Rs. ${totals[index].toFixed(2)}</td>
        `;
        tbody.appendChild(row);
    });
}

function updateMonthChart(months, totals) {
    const ctx = document.getElementById('monthChart').getContext('2d');

    if (monthChart) {
        monthChart.destroy();
    }

    monthChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: months,
            datasets: [{
                label: 'Total Expenses (Rs.)',
                data: totals,
                backgroundColor: 'rgba(16, 185, 129, 0.7)',
                borderColor: 'rgba(16, 185, 129, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true
                }
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                }
            }
        }
    });
}

// ============================================================================
// Format Numbers
// ============================================================================

function formatCurrency(value) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR'
    }).format(value);
}
