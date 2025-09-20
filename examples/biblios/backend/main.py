import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from dotenv import load_dotenv

from pydomain.core.module import Module, ModuleManager, DependsOn
from pydomain.core.dependency_injection import ServiceCollection
from pydomain.auth.authentication import AuthenticationService, AuthSettings
from pydomain.auth.authorization import (
    InMemoryPermissionStore, PermissionChecker,
    Permission, AuthorizationService
)

from api.books import router as books_router
from api.members import router as members_router
from api.circulation import router as circulation_router
from api.auth import router as auth_router
from api.statistics import router as statistics_router

# Load environment variables
load_dotenv()

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost/biblios")
engine = create_async_engine(DATABASE_URL, echo=True)
async_session = async_sessionmaker(engine, expire_on_commit=False)


async def get_session() -> AsyncSession:
    """Database session dependency"""
    async with async_session() as session:
        yield session


# Define modules
class AuthModule(Module):
    def get_name(self) -> str:
        return "AuthModule"

    def get_version(self) -> str:
        return "1.0.0"

    def configure(self) -> None:
        """Configure authentication and authorization"""
        # Setup authentication
        auth_settings = AuthSettings(
            secret_key=os.getenv("SECRET_KEY", "your-secret-key-change-in-production"),
            access_token_expire_minutes=30
        )
        auth_service = AuthenticationService(auth_settings)

        # Setup permissions
        permission_store = InMemoryPermissionStore()

        # Define permissions
        book_permissions = [
            Permission("Books.View", "View Books"),
            Permission("Books.Create", "Create Books"),
            Permission("Books.Update", "Update Books"),
            Permission("Books.Delete", "Delete Books"),
        ]

        member_permissions = [
            Permission("Members.View", "View Members"),
            Permission("Members.Create", "Create Members"),
            Permission("Members.Update", "Update Members"),
            Permission("Members.Delete", "Delete Members"),
            Permission("Members.Suspend", "Suspend Members"),
        ]

        circulation_permissions = [
            Permission("Circulation.Checkout", "Checkout Books"),
            Permission("Circulation.Return", "Return Books"),
            Permission("Circulation.Renew", "Renew Loans"),
            Permission("Circulation.Reserve", "Reserve Books"),
            Permission("Circulation.ViewLoans", "View Loans"),
            Permission("Circulation.ManageFines", "Manage Fines"),
        ]

        # Register all permissions
        for perm in book_permissions + member_permissions + circulation_permissions:
            permission_store.add_permission(perm)

        # Create permission checker and authorization service
        permission_checker = PermissionChecker(permission_store)
        authorization_service = AuthorizationService(permission_checker)

        # Store in app state (simplified for example)
        app.state.auth_service = auth_service
        app.state.permission_store = permission_store
        app.state.permission_checker = permission_checker
        app.state.authorization_service = authorization_service


@DependsOn(AuthModule)
class BibliosModule(Module):
    def get_name(self) -> str:
        return "BibliosModule"

    def get_version(self) -> str:
        return "1.0.0"

    def configure(self) -> None:
        """Configure Biblios application"""
        # Include routers
        app.include_router(auth_router, prefix="/api/auth", tags=["Authentication"])
        app.include_router(books_router, prefix="/api/books", tags=["Books"])
        app.include_router(members_router, prefix="/api/members", tags=["Members"])
        app.include_router(circulation_router, prefix="/api/circulation", tags=["Circulation"])
        app.include_router(statistics_router, prefix="/api/statistics", tags=["Statistics"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    # Initialize modules
    manager = ModuleManager()
    manager.register_module(AuthModule)
    manager.register_module(BibliosModule)
    manager.initialize_modules()

    yield

    # Cleanup
    manager.shutdown()
    await engine.dispose()


# Create FastAPI application
app = FastAPI(
    title="Biblios Library Management System",
    description="A complete library management system built with PyDomain Framework",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "Biblios Library Management System",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)