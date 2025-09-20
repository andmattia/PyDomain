# Biblios - Library Management System

A complete library management system built with PyDomain Framework, demonstrating domain-driven design principles and full-stack development with Python and React.

## Features

- **Book Management**: Add, edit, delete, and search books
- **Member Management**: Register library members and manage their profiles
- **Loan System**: Check out and return books with due date tracking
- **Fine Calculation**: Automatic late fee calculation
- **Reservation System**: Reserve books that are currently checked out
- **Dashboard**: Statistics and analytics for library operations
- **Multi-language Support**: English and Spanish interfaces
- **Role-Based Access**: Librarian and Member roles with different permissions

## Architecture

The application follows Domain-Driven Design with the following bounded contexts:

- **Catalog**: Book management and categorization
- **Membership**: Member registration and management
- **Circulation**: Loan, return, and reservation handling

## Prerequisites

- Python 3.9+
- Node.js 16+
- PostgreSQL 13+
- Redis (optional, for caching and background jobs)

## Installation & Setup

### Option 1: Using Poetry (Recommended)

#### Install Poetry (if not already installed)
```bash
# On macOS/Linux
curl -sSL https://install.python-poetry.org | python3 -

# On Windows (PowerShell)
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | py -

# Add Poetry to PATH (macOS/Linux)
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

#### Backend Setup with Poetry
```bash
cd examples/biblios/backend

# Copy environment variables
cp .env.example .env
# Edit .env with your database credentials

# IMPORTANT: Install dependencies (this will install PyDomain framework locally)
poetry install

# Activate the virtual environment (Poetry 2.0+)
# Option A: Use poetry run for each command
poetry run python seed_data.py
poetry run uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Option B: Activate the environment in your shell
# On macOS/Linux:
source $(poetry env info --path)/bin/activate
# On Windows (PowerShell):
& ((poetry env info --path) + "\Scripts\activate.ps1")
# On Windows (Command Prompt):
call ((poetry env info --path) + "\Scripts\activate.bat")

# Then run commands normally:
python seed_data.py
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Option C: Install the shell plugin (if you prefer the old behavior)
poetry self add poetry-plugin-shell
poetry shell
```

### Option 2: Using pip with Virtual Environment

#### Backend Setup with pip
```bash
cd examples/biblios/backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows (PowerShell):
venv\Scripts\Activate.ps1
# On Windows (Command Prompt):
venv\Scripts\activate.bat

# Copy environment variables
cp .env.example .env
# Edit .env with your database credentials

# Install dependencies
pip install -r requirements.txt

# Create database tables and seed data
python seed_data.py

# Run the application
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
cd examples/biblios/frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

The React app will be available at http://localhost:3000

## Database Setup (PostgreSQL)

If you don't have PostgreSQL installed:

### macOS
```bash
brew install postgresql
brew services start postgresql
createdb biblios
```

### Ubuntu/Debian
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo -u postgres createdb biblios
```

### Windows
Download and install PostgreSQL from https://www.postgresql.org/download/windows/

### Docker (Alternative)
```bash
docker run --name biblios-postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=biblios -p 5432:5432 -d postgres:13
```

## Quick Start Commands Summary

### Using Poetry (Recommended - Quick Version)
```bash
# Backend
cd examples/biblios/backend
poetry install
poetry run python seed_data.py
poetry run uvicorn main:app --reload

# Frontend (in a new terminal)
cd examples/biblios/frontend
npm install
npm run dev
```

### Using pip (Alternative - Quick Version)
```bash
# Backend
cd examples/biblios/backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python seed_data.py
uvicorn main:app --reload

# Frontend (in a new terminal)
cd examples/biblios/frontend
npm install
npm run dev
```

## Default Users

After seeding the database:
- **Librarian**: admin@biblios.com / Admin123!
- **Member**: john.doe@example.com / Member123!

## API Documentation

Once the backend is running, visit http://localhost:8000/docs for interactive Swagger UI documentation.

## Project Structure

```
biblios/
├── backend/
│   ├── domain/           # Domain entities and business logic
│   │   └── entities.py   # Book, Member, Loan, Reservation entities
│   ├── application/      # Application services and DTOs
│   │   ├── dtos.py      # Data Transfer Objects
│   │   └── services.py  # Business logic services
│   ├── infrastructure/  # Database and external services
│   │   └── database.py  # SQLAlchemy models
│   ├── api/             # FastAPI endpoints
│   │   ├── books.py     # Book endpoints
│   │   ├── members.py   # Member endpoints
│   │   └── circulation.py # Loan and reservation endpoints
│   ├── main.py          # FastAPI application entry point
│   ├── seed_data.py     # Database seeding script
│   ├── requirements.txt # Python dependencies (pip)
│   ├── pyproject.toml   # Poetry configuration
│   └── .env.example     # Environment variables template
│
└── frontend/
    ├── src/
    │   ├── components/  # Reusable React components
    │   ├── pages/      # Page components
    │   ├── services/   # API service layer
    │   ├── types/      # TypeScript type definitions
    │   └── App.tsx     # Main application component
    ├── package.json    # Node dependencies
    └── vite.config.ts  # Vite configuration
```

## Development

### Running Tests (Backend)
```bash
cd backend
# With Poetry
poetry run pytest

# With pip
pytest
```

### Code Formatting (Backend)
```bash
# With Poetry
poetry run black .
poetry run ruff .

# With pip
black .
ruff .
```

### Frontend Development
```bash
cd frontend
npm run lint      # Run ESLint
npm run build     # Build for production
npm run preview   # Preview production build
```

## Troubleshooting

### Poetry Shell Command Not Found (Poetry 2.0+)
Poetry 2.0+ removed the `shell` command by default. You have three options:

1. **Use `poetry run` prefix**:
   ```bash
   poetry run python seed_data.py
   poetry run uvicorn main:app --reload
   ```

2. **Manually activate the environment**:
   ```bash
   source $(poetry env info --path)/bin/activate
   ```

3. **Install the shell plugin**:
   ```bash
   poetry self add poetry-plugin-shell
   poetry shell
   ```

### Database Connection Error
- Ensure PostgreSQL is running
- Check database credentials in `.env` file
- Verify database exists: `psql -U postgres -c "\l"`

### Poetry Not Found
- Ensure Poetry is in PATH: `echo $PATH`
- Try running with full path: `~/.local/bin/poetry`
- Restart terminal after installation

### Port Already in Use
- Backend: Change port in `uvicorn` command or use `--port 8001`
- Frontend: Change port in `vite.config.ts`

### Module Import Errors (PyDomain Not Found)
If you get `ModuleNotFoundError: No module named 'pydomain'`:

1. **Ensure you're in the correct directory**: `cd examples/biblios/backend`
2. **Install dependencies with Poetry**: `poetry install` (this installs PyDomain locally)
3. **Check virtual environment is activated** or use `poetry run` prefix
4. **For pip users**: First install PyDomain framework:
   ```bash
   cd ../../../  # Go to PyDomain root
   pip install -e .
   cd examples/biblios/backend
   pip install -r requirements.txt
   ```

### Windows PowerShell Script Execution Error
If you get "cannot be loaded because running scripts is disabled" error:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

## Technology Stack

- **Backend**: Python 3.9+, FastAPI, SQLAlchemy, PostgreSQL, Alembic
- **Frontend**: React 18, TypeScript, Ant Design, React Query, Vite
- **Framework**: PyDomain (Python port of ABP Framework)

## License

MIT License

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request