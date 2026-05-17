# Changelog

All notable changes to ExpenseFlow will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Dual frontend support (Streamlit and HTML/CSS/JS)
- Database migration script for schema updates
- Debug panel for HTML frontend
- Comprehensive error logging
- Backend connection test page
- CORS support for frontend-backend communication

### Changed
- Database schema refactoring with proper foreign keys
- Improved error messages and user feedback
- Enhanced API documentation

### Fixed
- Fixed 500 errors with database schema compatibility
- Fixed fetch() blocking from file:// protocol

## [1.0.0] - 2024-08-26

### Added
- Initial release
- FastAPI backend with MySQL support
- Streamlit frontend dashboard
- Expense tracking with categories
- Analytics by category and month
- RESTful API endpoints
- Database schema and migrations
- Comprehensive test suite

### Features
- Add/Update daily expenses
- Visual analytics with charts
- Category-wise expense distribution
- Monthly trend analysis
- Interactive dashboard

---

For version history, see Git commits and pull requests.
