# Contributing to ExpenseFlow

Thank you for your interest in contributing to ExpenseFlow! We welcome contributions from everyone.

## How to Contribute

### 1. Fork the Repository
```bash
# Click "Fork" on GitHub
```

### 2. Clone Your Fork
```bash
git clone https://github.com/YOUR_USERNAME/Expense_Management.git
cd Expense_Management
```

### 3. Create a New Branch
```bash
git checkout -b feature/your-feature-name
# or
git checkout -b bugfix/issue-description
```

### 4. Set Up Development Environment
```bash
# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r Requirements.txt
```

### 5. Make Your Changes

- Write clean, readable code
- Follow PEP 8 style guide for Python
- Add comments for complex logic
- Test your changes thoroughly

### 6. Commit and Push
```bash
git add .
git commit -m "Clear description of your changes"
git push origin feature/your-feature-name
```

### 7. Create a Pull Request

- Go to your fork on GitHub
- Click "Create Pull Request"
- Provide a clear description of changes
- Reference any related issues

## Code Standards

### Python
- Follow PEP 8
- Use meaningful variable names
- Add docstrings to functions
- Keep functions focused and small

### JavaScript
- Use consistent indentation (2 or 4 spaces)
- Add comments for complex logic
- Use const/let instead of var
- Use modern ES6+ syntax

### HTML/CSS
- Semantic HTML
- Mobile-responsive design
- Well-organized CSS

## Testing

Before submitting a PR:
```bash
pytest tests/
```

## Reporting Issues

When reporting bugs, please include:
- Clear description of the issue
- Steps to reproduce
- Expected behavior
- Actual behavior
- Environment details (OS, Python version, etc.)
- Screenshots if applicable

## Feature Requests

Provide:
- Clear description of the feature
- Why it would be useful
- Possible implementation approach

## Licensing

By contributing, you agree that your contributions will be licensed under the MIT License.

## Questions?

Feel free to:
- Open an issue
- Discuss in PR comments
- Create a discussion thread

Thank you for contributing! 🙌
