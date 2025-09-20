# PyDomain Framework

A Python port of the ABP Framework with React UI, providing a complete domain-driven design (DDD) application framework.

## Overview

PyDomain is a comprehensive application framework that ports the core concepts and features of ABP Framework from C#/.NET to Python, and from Angular to React. It provides a solid foundation for building modular, maintainable, and scalable applications following domain-driven design principles.

## Features

### Core Framework
- **Modular Architecture**: Build applications with reusable modules
- **Dependency Injection**: Built-in IoC container for managing dependencies
- **Domain-Driven Design**: Complete DDD implementation with entities, aggregates, repositories, and domain services
- **CQRS Support**: Command Query Responsibility Segregation pattern implementation
- **Event-Driven Architecture**: Domain events and event bus implementation

### Authentication & Authorization
- **JWT Authentication**: Secure token-based authentication
- **Permission System**: Fine-grained permission management
- **Role-Based Access Control**: Flexible RBAC implementation
- **Password Security**: Built-in password hashing and validation

### Data Access
- **Repository Pattern**: Generic repository implementation
- **Unit of Work**: Transaction management
- **Multiple Database Support**: PostgreSQL, MySQL, MongoDB support
- **Audit Logging**: Automatic tracking of entity changes

### Web Framework
- **FastAPI Integration**: High-performance async web API
- **Auto API Controllers**: Automatic REST API generation from application services
- **Swagger/OpenAPI**: Built-in API documentation
- **CORS Support**: Configurable cross-origin resource sharing

### UI Framework (React)
- **Component Library**: Reusable React components
- **State Management**: Redux Toolkit integration
- **Permission Guards**: UI-level permission checking
- **Internationalization**: Multi-language support
- **Theme System**: Customizable theming

## Installation

### Backend (Python)

```bash
cd pydomain
pip install poetry
poetry install
```

### Frontend (React)

```bash
cd pydomain-ui
npm install
```

## Quick Start

### 1. Create a Python Application

```python
from pydomain.core.module import Module, ModuleManager
from pydomain.web import WebModule
from pydomain.auth import AuthModule

class AppModule(Module):
    def get_name(self) -> str:
        return "AppModule"

    def get_version(self) -> str:
        return "1.0.0"

    def get_dependencies(self) -> list:
        return ["WebModule", "AuthModule"]

    def configure(self) -> None:
        # Configure your application
        pass

# Initialize the application
manager = ModuleManager()
manager.register_module(WebModule)
manager.register_module(AuthModule)
manager.register_module(AppModule)
manager.initialize_modules()
```

### 2. Define a Domain Entity

```python
from pydomain.ddd.domain import AuditedAggregateRoot
from typing import Optional

class Product(AuditedAggregateRoot[str]):
    def __init__(self, id: Optional[str] = None, name: str = "", price: float = 0.0):
        super().__init__(id)
        self.name = name
        self.price = price
        self.description: Optional[str] = None
        self.stock_quantity: int = 0

    def update_stock(self, quantity: int) -> None:
        self.stock_quantity = quantity
        self.add_domain_event(StockUpdatedEvent(self.id, quantity))
```

### 3. Create an Application Service

```python
from pydomain.ddd.application import CrudAppService
from pydantic import BaseModel

class ProductDto(BaseModel):
    id: Optional[str]
    name: str
    price: float
    description: Optional[str]
    stock_quantity: int

class ProductService(CrudAppService[ProductDto, str]):
    async def map_to_dto(self, entity: Product) -> ProductDto:
        return ProductDto(
            id=entity.id,
            name=entity.name,
            price=entity.price,
            description=entity.description,
            stock_quantity=entity.stock_quantity
        )
```

### 4. Create React Components

```tsx
import { EntityTable, EntityForm } from '@/components'
import { productService } from '@/services/product.service'

const ProductList = () => {
  const columns = [
    { title: 'Name', dataIndex: 'name', key: 'name' },
    { title: 'Price', dataIndex: 'price', key: 'price' },
    { title: 'Stock', dataIndex: 'stock_quantity', key: 'stock' }
  ]

  return (
    <EntityTable
      entityName="Product"
      columns={columns}
      queryKey={['products']}
      fetchFn={productService.getList}
      deleteFn={productService.delete}
      createPermission="Products.Create"
      updatePermission="Products.Update"
      deletePermission="Products.Delete"
    />
  )
}
```

## Project Structure

```
PyDomain/
├── pydomain/               # Python framework
│   ├── core/              # Core modules and DI
│   ├── ddd/               # Domain-driven design components
│   ├── auth/              # Authentication & authorization
│   ├── data/              # Data access layer
│   ├── web/               # Web framework integration
│   ├── localization/      # i18n support
│   ├── settings/          # Configuration management
│   └── multitenancy/      # Multi-tenant support
│
├── pydomain-ui/           # React UI framework
│   ├── src/
│   │   ├── components/    # Reusable components
│   │   ├── pages/        # Page components
│   │   ├── services/     # API services
│   │   ├── store/        # Redux store
│   │   ├── contexts/     # React contexts
│   │   └── hooks/        # Custom hooks
│   └── package.json
│
└── examples/             # Example applications
```

## Advanced Features

### Multi-Tenancy
```python
from pydomain.multitenancy import TenantModule, Tenant

class MyAppModule(Module):
    def get_dependencies(self):
        return ["TenantModule"]

    def configure(self):
        # Configure multi-tenant support
        pass
```

### Background Jobs
```python
from pydomain.background import BackgroundJob, JobManager

@background_job
async def send_email_job(email: str, subject: str, body: str):
    # Send email implementation
    pass

# Schedule the job
job_manager.enqueue(send_email_job, "user@example.com", "Welcome", "...")
```

### Event Bus
```python
from pydomain.events import EventBus, DomainEventHandler

class OrderCreatedHandler(DomainEventHandler):
    async def handle(self, event: OrderCreatedEvent):
        # Handle the event
        pass

event_bus.subscribe(OrderCreatedEvent, OrderCreatedHandler())
```

## Configuration

### Backend Configuration
```python
# config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str = "postgresql://localhost/pydomain"
    secret_key: str = "your-secret-key"
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 30

    class Config:
        env_file = ".env"
```

### Frontend Configuration
```typescript
// .env
VITE_API_URL=http://localhost:8000/api
VITE_APP_NAME=PyDomain App
```

## Contributing

Contributions are welcome! Please read our contributing guidelines and submit pull requests to our repository.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

This project is a port of the [ABP Framework](https://github.com/abpframework/abp) to Python and React. We acknowledge and appreciate the original work by the ABP team.

## Support

For issues, questions, and discussions, please use the GitHub issues page.

## Roadmap

- [ ] Complete MongoDB integration
- [ ] Add GraphQL support
- [ ] Implement real-time features with WebSockets
- [ ] Add microservices support
- [ ] Create CLI tool for code generation
- [ ] Add more UI components
- [ ] Implement mobile app support with React Native