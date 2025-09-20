# REGOLE COMPLETE PORTING & MIGRAZIONE - CLAUDE CODE

## INDICE
- [Struttura Generale Progetto](#struttura-generale-progetto)
- [Backend - C# → Python](#backend---cs--python)
- [Frontend - Angular → React](#frontend---angular--react)

---

## STRUTTURA GENERALE PROGETTO

### ORGANIZZAZIONE ROOT
```
progetto-migrazione/
├── backend/                 # Applicazione Python (ex-C#)
│   ├── src/
│   │   ├── domain/
│   │   ├── application/
│   │   ├── infrastructure/
│   │   └── api/
│   ├── tests/
│   ├── requirements.txt
│   ├── Dockerfile
│   └── README.md
├── frontend/                # Applicazione React (ex-Angular)
│   ├── src/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── context/
│   │   ├── services/
│   │   ├── types/
│   │   ├── utils/
│   │   └── pages/
│   ├── public/
│   ├── tests/
│   ├── package.json
│   ├── vite.config.ts
│   ├── Dockerfile
│   └── README.md
├── docker-compose.yml       # Orchestrazione containers
├── .github/                 # CI/CD workflows
│   └── workflows/
├── docs/                    # Documentazione progetto
│   ├── migration-plan.md
│   ├── architecture.md
│   └── api-docs/
└── README.md               # Overview generale progetto
```

### VANTAGGI ORGANIZZAZIONE
- **Separazione chiara**: Backend e frontend completamente isolati
- **Indipendenza tecnologica**: Stack diversi, cicli di release indipendenti  
- **Team autonomi**: Possibilità di team specializzati per layer
- **Deployment flessibile**: Container separati, scalabilità indipendente
- **Development workflow**: Sviluppo parallelo senza conflitti

### CONSTRAINT OBBLIGATORI

#### ESCLUSIONI DALLA MIGRAZIONE
- **BLAZOR**: Tutto il codice Blazor va IGNORATO completamente
- **Studio/Source-codes**: Cartelle di sviluppo, template, generatori di codice
- **Tools .NET**: Utility, helper, strumenti specifici per dotnet
- **IDE Files**: .vs/, .vscode/, .idea/, bin/, obj/
- **Build Artifacts**: Risultati compilazione, cache, temporary files

#### FILE PATTERNS DA IGNORARE
```gitignore
# BLAZOR - DA ESCLUDERE COMPLETAMENTE
**/*blazor*/**
**/*Blazor*/**
**/Components/**
**/Pages/**/*.razor
**/Shared/**/*.razor
**/*.razor
**/*.razor.cs
**/*.razor.css

# DOTNET TOOLS - DA ESCLUDERE
**/studio/**
**/source-codes/**
**/Studio/**
**/Source-codes/**
**/tools/**
**/Tools/**
**/generators/**
**/scaffolding/**
**/templates/**

# BUILD & IDE - DA ESCLUDERE  
**/bin/**
**/obj/**
**/.vs/**
**/.vscode/**
**/.idea/**
**/packages/**
**/node_modules/**
**/*.user
**/*.suo
**/*.cache

# DOTNET SPECIFICI - DA ESCLUDERE
**/*.csproj.user
**/Properties/launchSettings.json
**/appsettings.Development.json
**/Migrations/**/*.Designer.cs
**/*migrations*/**
```

#### CRITERI DI SELEZIONE
```bash
# File DA MIGRARE (whitelist)
- Controllers/ API endpoints
- Models/ Domain entities  
- Services/ Business logic
- Repositories/ Data access
- DTOs/ Data transfer objects
- Configurations/ App settings
- Tests/ Unit/Integration tests

# File DA IGNORARE (blacklist)  
- Tutto Blazor (UI components)
- Tools e utilities .NET
- File di build e cache
- Template e scaffolding
- Migration artifacts
```

#### PYTHON ENVIRONMENT
- **SEMPRE UTILIZZARE AMBIENTI VIRTUALI**: Mai installare pacchetti nel sistema globale
- **venv o virtualenv**: Creare ambiente isolato per ogni progetto
- **requirements.txt**: Gestione dipendenze con versioni pinned
- **NO CONDA**: Utilizzare solo pip + venv per consistency

#### DATABASE STRATEGY  
- **MAI INSTALLAZIONE LOCALE**: Database sempre in container Docker
- **Docker Compose**: Gestione orchestrata dei servizi database
- **Persistent Volumes**: Dati persistenti tra restart container
- **Backup Strategy**: Script automatici per backup dati

#### NETWORK PORTS (NON STANDARD)
```
Backend API:     5001  (invece di 8000/5000)
Frontend Dev:    3001  (invece di 3000)
PostgreSQL:      5433  (invece di 5432)
Redis:          6380  (invece di 6379)
MongoDB:       27018  (invece di 27017)
MySQL:          3307  (invece di 3306)
Elasticsearch:  9201  (invece di 9200)
```

#### SICUREZZA NETWORK
- **Evitare conflitti**: Porte non standard prevengono conflitti con altri servizi
- **Port mapping**: Docker compose gestisce mapping interno/esterno
- **Firewall friendly**: Porte > 1024 non richiedono privilegi amministratore

---

## BACKEND - C# → PYTHON

### OBIETTIVO PRINCIPALE
Convertire applicazioni C# in Python mantenendo l'architettura DDD e i pattern a microservizi, preservando la logica di business e migliorando dove possibile.

### APPROCCIO METODOLOGICO
1. **ANALISI BACKWARDS**: Partire sempre dall'obiettivo finale del porting
2. **MAPPATURA ARCHITETTURALE**: Identificare bounded context prima della conversione tecnica
3. **PRESERVAZIONE SEMANTICA**: Mantenere la stessa logica di business, non solo sintassi

### MAPPATURE TECNOLOGICHE STANDARD

#### Framework & Libraries
- ASP.NET Core → FastAPI (API moderne) o Django (full-stack)
- Entity Framework → SQLAlchemy + Alembic (migrations)
- Microsoft.Extensions.DI → dependency-injector o FastAPI DI
- MassTransit/RabbitMQ → Celery + Redis/RabbitMQ
- SignalR → WebSockets con asyncio o Socket.IO
- xUnit/NUnit → pytest con fixtures

#### Patterns DDD
- **Entities**: C# classes → Python dataclasses con __post_init__ validation
- **Value Objects**: C# structs → frozen dataclasses o Pydantic models
- **Aggregates**: Mantenere invarianti con property setters
- **Domain Services**: Classi con dependency injection
- **Repository Pattern**: ABC + concrete implementations
- **Domain Events**: Observer pattern o event dispatcher

#### Tipi e Strutture
- `List<T>` → `List[T]` (type hints)
- `Dictionary<K,V>` → `Dict[K,V]` o `dict[K,V]` (Python 3.9+)
- `Nullable<T>` → `Optional[T]`
- `Task<T>` → `async def` functions returning `T`
- `IEnumerable<T>` → `Iterator[T]` o `List[T]`

### REGOLE DI CONVERSIONE

#### 1. STRUTTURA PROGETTO
```
backend/
├── src/
│   ├── domain/           # Domain layer (business logic)
│   ├── application/      # Application services
│   ├── infrastructure/   # Data access, external services
│   └── api/             # Controllers/endpoints
├── tests/               # Test suite
├── requirements.txt     # Python dependencies
├── Dockerfile          # Container configuration
└── README.md           # Setup instructions
```

#### 2. DEPENDENCY INJECTION
```python
# Preferire dependency-injector per DI complesso
from dependency_injector import containers, providers

class Container(containers.DeclarativeContainer):
    config = providers.Configuration()
    database = providers.Singleton(Database, config.db_url)
    repository = providers.Factory(UserRepository, database)
```

#### 3. DOMAIN ENTITIES
```python
from dataclasses import dataclass
from typing import Optional
import uuid

@dataclass
class User:
    id: uuid.UUID
    email: str
    name: str
    
    def __post_init__(self):
        self._validate()
    
    def _validate(self):
        if not self.email or '@' not in self.email:
            raise ValueError("Invalid email")
```

#### 4. ASYNC/AWAIT CONVERSION
- Convertire tutti i `Task<T>` in funzioni `async def`
- Utilizzare `aiohttp` per HTTP clients
- `asyncio.gather()` per operazioni parallele

#### 5. CONFIGURATION & ENVIRONMENT SETUP
```bash
# Setup ambiente virtuale (OBBLIGATORIO)
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dipendenze in ambiente isolato
pip install --upgrade pip
pip install -r requirements.txt

# Verifica ambiente isolato
which python  # Deve puntare a ./venv/bin/python
which pip     # Deve puntare a ./venv/bin/pip
```

- `appsettings.json` → `pydantic.BaseSettings` + environment variables
- Mantenere la stessa struttura gerarchica
- **SEMPRE** utilizzare file `.env` per configurazioni locali
- **MAI** hardcodare connection string - sempre da environment

#### 6. DATABASE SETUP (SOLO DOCKER)
```bash
# Avvio database containerizzati
docker-compose up -d db redis

# Verifica connessioni
docker-compose exec db psql -U user -d dbname -c "SELECT version();"
docker-compose exec redis redis-cli ping

# Backup e restore
docker-compose exec db pg_dump -U user dbname > backup.sql
docker-compose exec -T db psql -U user dbname < backup.sql
```

### BEST PRACTICES SPECIFICHE

#### Error Handling
```python
# Da Exception inheritance a custom exceptions
class DomainException(Exception):
    """Base domain exception"""
    
class UserNotFoundError(DomainException):
    """User not found in repository"""
```

#### Logging
```python
import structlog
# Mantenere stesso livello di structured logging
logger = structlog.get_logger()
```

#### Testing
```python
import pytest
from unittest.mock import AsyncMock

@pytest.fixture
async def user_repository():
    return AsyncMock(spec=UserRepository)

@pytest.fixture(scope="session")
def docker_compose_file():
    return "docker-compose.test.yml"

@pytest.fixture(scope="session") 
def postgres_service():
    return {
        "port": 5433,
        "user": "user",
        "password": "pass",
        "database": "test_db"
    }
```

#### Dockerfile Backend (Multi-stage con venv)
```dockerfile
# backend/Dockerfile
FROM python:3.11-slim as builder

WORKDIR /app
COPY requirements.txt .

# Crea virtual environment nel container
RUN python -m venv venv
ENV PATH="/app/venv/bin:$PATH"

# Install dipendenze in venv
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Stage finale
FROM python:3.11-slim

WORKDIR /app

# Copia virtual environment dal builder
COPY --from=builder /app/venv /app/venv
ENV PATH="/app/venv/bin:$PATH"

# Copia codice applicazione
COPY src/ src/
COPY alembic/ alembic/
COPY alembic.ini .

# Non-root user per sicurezza
RUN useradd --create-home --shell /bin/bash appuser && \
    chown -R appuser:appuser /app
USER appuser

EXPOSE 5001

CMD ["python", "-m", "uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "5001"]
```

### PRIORITÀ DI CONVERSIONE
1. **Domain Layer** (logica business) - SOLO .cs files, NO .razor
2. **Application Services** (use cases) - Controllers API, NO Blazor components  
3. **Infrastructure** (repositories, external services) - Data access layer
4. **API Layer** (controllers) - Web API endpoints, NO Blazor pages
5. **Tests** (mantenere copertura equivalente) - Unit/Integration tests

### ANALISI CODICE ESISTENTE
#### Pre-Migrazione Audit
```bash
# Scansione cartelle rilevanti
find . -name "*.cs" -not -path "*/bin/*" -not -path "*/obj/*" \
       -not -path "*blazor*" -not -path "*Blazor*" \
       -not -name "*.razor.cs" | head -20

# Conta file per tipologia
echo "API Controllers:" && find . -path "*/Controllers/*.cs" | wc -l
echo "Domain Models:" && find . -path "*/Models/*.cs" -o -path "*/Domain/*.cs" | wc -l  
echo "Services:" && find . -path "*/Services/*.cs" | wc -l
echo "Repositories:" && find . -path "*Repository*.cs" | wc -l

# File Blazor da IGNORARE (per verifica)
echo "Blazor files (IGNORE):" && find . -name "*.razor" -o -name "*.razor.cs" | wc -l
```

#### Struttura Target da Migrare
```
src-csharp/                    # Source originale
├── Controllers/               # → backend/src/api/
│   ├── UserController.cs     # ✅ MIGRARE
│   └── ProductController.cs  # ✅ MIGRARE
├── Models/                   # → backend/src/domain/
│   ├── User.cs              # ✅ MIGRARE  
│   └── Product.cs           # ✅ MIGRARE
├── Services/                # → backend/src/application/
│   ├── UserService.cs       # ✅ MIGRARE
│   └── ProductService.cs    # ✅ MIGRARE
├── Repositories/            # → backend/src/infrastructure/
│   ├── IUserRepository.cs   # ✅ MIGRARE
│   └── UserRepository.cs    # ✅ MIGRARE
├── Components/              # ❌ IGNORARE (Blazor)
├── Pages/                   # ❌ IGNORARE (Blazor)  
├── studio/                  # ❌ IGNORARE (Tools)
├── source-codes/            # ❌ IGNORARE (Templates)
└── bin/                     # ❌ IGNORARE (Build)
```

### ANALOGIE DA UTILIZZARE
- "Traduzione architettonica mantenendo la pianta dell'edificio"
- "Cambio motore mantenendo la carrozzeria e l'ergonomia"
- "Porting come migrazione città: stessa urbanistica, nuove tecnologie"

### OUTPUT REQUIREMENTS
- **Ambiente virtuale obbligatorio**: Codice Python 3.9+ in venv isolato
- **Type hints completi**: Tutti i tipi specificati
- **Docstrings**: Stile Google/NumPy per documentazione
- **Tests**: Coverage >= 80% con pytest
- **Database**: Solo container Docker, mai installazione locale
- **Porte**: Solo porte non standard (5001 per API, 5433 per PostgreSQL, etc.)
- **Dependencies**: requirements.txt con versioni pinned (==x.y.z)
- **Environment**: File .env per config locali
- **README**: Istruzioni setup con virtual environment
- **Dockerfile**: Multi-stage build con venv

### DOMANDE DA FARE SEMPRE
1. Qual è l'obiettivo del porting? (performance, ecosistema, team skills)
2. Ci sono integrazioni specifiche da mantenere?
3. Vincoli di performance o deployment?
4. Preferenze per framework specifici?
5. **AMBIENTE**: Team usa già virtual environments per Python?
6. **PORTE**: Ci sono servizi esistenti su porte standard da evitare?
7. **DATABASE**: Familiarità team con Docker per database?
8. **NETWORK**: Configurazioni firewall o proxy particolari?
9. **BLAZOR**: Confermi che tutto Blazor va ignorato? (Components, Pages, .razor)
10. **TOOLS**: Ci sono utilities custom in studio/ o source-codes/ da preservare?
11. **API SCOPE**: Solo Web API controllers o anche altri endpoint?

---

## FRONTEND - ANGULAR → REACT

### OBIETTIVO PRINCIPALE
Convertire applicazioni Angular in React mantenendo UX, architettura dei componenti e logica di business, modernizzando dove possibile verso pattern React idiomatici.

### APPROCCIO METODOLOGICO
1. **ANALISI BACKWARDS**: Identificare l'esperienza utente finale desiderata
2. **COMPONENT MAPPING**: Tradurre albero componenti Angular in component tree React
3. **STATE ARCHITECTURE**: Convertire servizi Angular in context/hooks/state management

### MAPPATURE TECNOLOGICHE STANDARD

#### Framework & Ecosystem
- **Angular CLI** → **Vite** + TypeScript (build veloce) o Create React App
- **Angular Material** → **Material-UI (MUI)** o **Ant Design** o **Chakra UI**
- **RxJS Observables** → **React Query/TanStack Query** + **SWR** per data fetching
- **Angular Router** → **React Router v6**
- **Angular Forms** → **React Hook Form** + **Zod** validation
- **Angular HTTP Client** → **Axios** o **fetch** con custom hooks
- **Angular Testing** → **Jest** + **React Testing Library**

#### State Management
```
NgRx Store → Redux Toolkit (RTK) + RTK Query
Angular Services (singleton) → React Context + useContext
BehaviorSubject → useState + useEffect + custom hooks
Angular Dependency Injection → React Context Providers + Custom Hooks
```

### REGOLE DI CONVERSIONE

#### 1. STRUTTURA PROGETTO
```
frontend/
├── src/
│   ├── components/          # Reusable UI components
│   │   ├── ui/             # Basic UI elements (buttons, inputs)
│   │   └── features/       # Feature-specific components
│   ├── hooks/              # Custom React hooks (ex-services logic)
│   ├── context/            # React Context providers
│   ├── services/           # API calls, utilities
│   ├── types/              # TypeScript definitions
│   ├── utils/              # Helper functions
│   └── pages/              # Route-level components (ex-routed components)
├── public/                 # Static assets
├── tests/                  # Test suite
├── package.json           # Node dependencies
├── vite.config.ts         # Build configuration
├── Dockerfile             # Container configuration
└── README.md              # Setup instructions
```

#### 2. COMPONENT CONVERSION

##### Angular Component → React Component
```typescript
// ANGULAR (esempio)
@Component({
  selector: 'user-profile',
  template: `<div>{{user.name}}</div>`,
  styleUrls: ['./user-profile.scss']
})
export class UserProfileComponent implements OnInit {
  @Input() userId: string;
  user: User;
  
  constructor(private userService: UserService) {}
  
  ngOnInit() {
    this.userService.getUser(this.userId).subscribe(user => {
      this.user = user;
    });
  }
}

// REACT (conversione)
interface UserProfileProps {
  userId: string;
}

const UserProfile: React.FC<UserProfileProps> = ({ userId }) => {
  const { data: user, isLoading } = useUser(userId);
  
  if (isLoading) return <div>Loading...</div>;
  
  return <div>{user?.name}</div>;
};
```

#### 3. SERVICES → CUSTOM HOOKS
```typescript
// ANGULAR SERVICE
@Injectable()
export class UserService {
  constructor(private http: HttpClient) {}
  
  getUser(id: string): Observable<User> {
    return this.http.get<User>(`/api/users/${id}`);
  }
}

// REACT HOOK
const useUser = (userId: string) => {
  return useQuery({
    queryKey: ['user', userId],
    queryFn: () => fetch(`/api/users/${userId}`).then(res => res.json()),
    enabled: !!userId
  });
};
```

#### 4. ROUTING CONVERSION
```typescript
// ANGULAR ROUTES
const routes: Routes = [
  { path: 'users/:id', component: UserDetailComponent },
  { path: 'users', component: UserListComponent }
];

// REACT ROUTER
const AppRoutes = () => (
  <Routes>
    <Route path="/users/:id" element={<UserDetail />} />
    <Route path="/users" element={<UserList />} />
  </Routes>
);
```

#### 5. FORMS MIGRATION
```typescript
// ANGULAR REACTIVE FORMS
this.userForm = this.fb.group({
  name: ['', [Validators.required, Validators.minLength(2)]],
  email: ['', [Validators.required, Validators.email]]
});

// REACT HOOK FORM + ZOD
const schema = z.object({
  name: z.string().min(2),
  email: z.string().email()
});

const { register, handleSubmit, formState: { errors } } = useForm({
  resolver: zodResolver(schema)
});
```

### PATTERN SPECIFICI DI CONVERSIONE

#### 1. LIFECYCLE HOOKS
```typescript
// Angular → React
ngOnInit() → useEffect(() => {}, [])
ngOnDestroy() → useEffect(() => { return () => cleanup }, [])
ngOnChanges() → useEffect(() => {}, [props])
```

#### 2. DEPENDENCY INJECTION → CONTEXT
```typescript
// ANGULAR DI
constructor(
  private userService: UserService,
  private authService: AuthService
) {}

// REACT CONTEXT
const UserContext = createContext<UserService | null>(null);
const AuthContext = createContext<AuthService | null>(null);

const useUserService = () => {
  const context = useContext(UserContext);
  if (!context) throw new Error('useUserService must be used within UserProvider');
  return context;
};
```

#### 3. OBSERVABLES → REACT PATTERNS
```typescript
// ANGULAR OBSERVABLES
this.user$ = this.userService.getUser(id);
this.users$ = this.userService.getUsers().pipe(
  map(users => users.filter(u => u.active))
);

// REACT HOOKS
const { data: user } = useUser(id);
const { data: users } = useUsers();
const activeUsers = useMemo(() => 
  users?.filter(u => u.active) || [], [users]
);
```

### MIGRAZIONE STATE MANAGEMENT

#### NgRx → Redux Toolkit
```typescript
// NGRX ACTIONS
export const loadUsers = createAction('[User] Load Users');
export const loadUsersSuccess = createAction(
  '[User] Load Users Success',
  props<{ users: User[] }>()
);

// RTK SLICE
const userSlice = createSlice({
  name: 'users',
  initialState: { users: [], loading: false },
  reducers: {},
  extraReducers: (builder) => {
    builder.addCase(fetchUsers.fulfilled, (state, action) => {
      state.users = action.payload;
      state.loading = false;
    });
  }
});
```

### BEST PRACTICES SPECIFICHE

#### 1. PERFORMANCE
- Utilizzare `React.memo()` per componenti puri (equivalente a OnPush)
- `useMemo()` e `useCallback()` per ottimizzazioni (sostituiscono trackBy)
- Lazy loading con `React.lazy()` e `Suspense`

#### 2. STYLING
```typescript
// Angular Material → MUI
<mat-button color="primary">Click</mat-button>
// ↓
<Button variant="contained" color="primary">Click</Button>

// SCSS Modules → CSS-in-JS o Styled Components
import styles from './component.module.scss';
// ↓
import styled from '@emotion/styled';
const StyledButton = styled.button`...`;
```

#### 3. TESTING MIGRATION
```typescript
// ANGULAR TESTING
TestBed.configureTestingModule({
  declarations: [UserComponent],
  providers: [UserService]
});

// REACT TESTING LIBRARY
render(
  <QueryClient>
    <UserComponent userId="123" />
  </QueryClient>
);
```

### PRIORITÀ DI CONVERSIONE
1. **Shared Components** (ui components library)
2. **Services → Hooks** (data layer)
3. **Core Pages/Routes** (routing structure)
4. **Feature Components** (business logic components)
5. **State Management** (NgRx → RTK se necessario)
6. **Forms & Validation**
7. **Testing Suite**

### ANALOGIE DA UTILIZZARE
- "Ristrutturazione mantenendo la pianta: stesso layout, nuove fondamenta"
- "Traduzione linguistica: stesso significato, sintassi diversa"
- "Cambio architettonico: da grattacielo monolitico a complesso modulare"

### STRUMENTI DI MIGRAZIONE
- **Angular-to-React codemod** per conversioni automatiche base
- **Storybook** per documentare componenti durante migrazione (porta 6007)
- **Chromatic** per visual regression testing
- **Bundle analyzer** per verificare dimensioni bundle

#### Package.json Frontend (Porte Non Standard)
```json
{
  "name": "frontend-react",
  "version": "1.0.0",
  "scripts": {
    "dev": "vite --port 3001 --host 0.0.0.0",
    "build": "vite build",
    "test": "vitest",
    "test:e2e": "playwright test",
    "storybook": "storybook dev -p 6007",
    "build-storybook": "storybook build"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.8.0",
    "@tanstack/react-query": "^4.24.0",
    "react-hook-form": "^7.43.0",
    "zod": "^3.20.0"
  },
  "devDependencies": {
    "vite": "^4.1.0",
    "@vitejs/plugin-react": "^3.1.0",
    "typescript": "^4.9.0",
    "vitest": "^0.28.0",
    "@playwright/test": "^1.31.0",
    "@storybook/react": "^6.5.0"
  }
}
```

#### Vite Config (Frontend)
```typescript
// frontend/vite.config.ts
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3001,
    host: '0.0.0.0',
    proxy: {
      '/api': {
        target: 'http://localhost:5001',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, '')
      }
    }
  },
  build: {
    sourcemap: true,
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['react', 'react-dom', 'react-router-dom'],
          ui: ['@mui/material', '@mui/icons-material']
        }
      }
    }
  }
})
```

### OUTPUT REQUIREMENTS
- **React 18+** con TypeScript
- **Hooks-based architecture** (no class components)  
- **Porte non standard**: 3001 per dev server (evita conflitti)
- **Environment variables**: REACT_APP_API_URL=http://localhost:5001
- **Component library documentation** (Storybook su porta 6007)
- **Unit tests** con RTL
- **E2E tests** con Playwright/Cypress
- **Performance budgets** equivalenti ad Angular
- **Accessibility compliance** mantenuta
- **Bundle analyzer** setup per monitoring dimensioni

### DOMANDE DA FARE SEMPRE
1. Quali sono i componenti più critici per il business?
2. Ci sono dipendenze specifiche di Angular da mantenere?
3. Preferenze per state management (Context vs Redux)?
4. Necessità di SSR (Next.js) o SPA?
5. Timeline di migrazione (big bang vs incrementale)?
6. Team skills: conoscenza React esistente?

---

## NOTE GENERALI

### FILOSOFIA GENERALE
- **Backwards thinking**: Partire sempre dall'obiettivo finale
- **Preservazione dell'architettura**: Mantenere bounded context e responsabilità
- **Modernizzazione incrementale**: Migliorare dove possibile senza stravolgere
- **Analogie architetturali**: Utilizzare metafore per spiegare trasformazioni complesse

### CHECKLIST PRE-MIGRAZIONE
- [ ] **Analisi dipendenze critiche**
- [ ] **Esclusione Blazor**: Verificato che tutti i .razor files sono stati ignorati
- [ ] **Mappatura API controllers**: Solo Web API, no Blazor pages  
- [ ] **Identificazione Domain layer**: Models/Entities senza Blazor components
- [ ] **Services mapping**: Business logic separata da UI Blazor
- [ ] **Test coverage esistente**: Solo per backend logic, no UI tests
- [ ] **Valutazione timeline e risorse**
- [ ] **Setup ambiente di sviluppo parallelo**
- [ ] **Strategia di deployment** (blue/green, canary)
- [ ] **Virtual environment setup**: Python venv configurato
- [ ] **Docker database**: Containers pronti per PostgreSQL/Redis
- [ ] **Porte non standard**: Verificato che 5001, 3001, 5433, 6380 siano libere

### SUCCESS METRICS
- **Funzionalità**: Parità feature 100%
- **Performance**: Equivalente o migliore
- **Test Coverage**: >= coverage originale
- **Developer Experience**: Migliorata
- **Maintenance**: Codice più pulito e manutenibile

### WORKFLOW DI MIGRAZIONE CONSIGLIATO

### WORKFLOW DI MIGRAZIONE CONSIGLIATO

#### Docker Compose Setup
```yaml
# docker-compose.yml
version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "5001:5001"  # Porta non standard per evitare conflitti
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5433/dbname
      - REDIS_URL=redis://redis:6380
      - PORT=5001
    depends_on:
      - db
      - redis
    volumes:
      - ./backend:/app  # Per development hot reload
    command: >
      sh -c "python -m venv venv &&
             source venv/bin/activate &&
             pip install -r requirements.txt &&
             python -m uvicorn api.main:app --host 0.0.0.0 --port 5001 --reload"
  
  frontend:
    build: ./frontend
    ports:
      - "3001:3001"  # Porta non standard per evitare conflitti
    environment:
      - REACT_APP_API_URL=http://localhost:5001
      - PORT=3001
    depends_on:
      - backend
    volumes:
      - ./frontend/src:/app/src  # Per development hot reload
      - ./frontend/public:/app/public
  
  db:
    image: postgres:15-alpine
    ports:
      - "5433:5432"  # Porta esterna non standard
    environment:
      POSTGRES_DB: dbname
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
      POSTGRES_INITDB_ARGS: "--auth-host=scram-sha-256"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./backend/scripts/init.sql:/docker-entrypoint-initdb.d/init.sql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U user -d dbname"]
      interval: 30s
      timeout: 10s
      retries: 3
  
  redis:
    image: redis:7-alpine
    ports:
      - "6380:6379"  # Porta esterna non standard
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 30s
      timeout: 3s
      retries: 3

  # Servizi aggiuntivi con porte non standard
  mongo:
    image: mongo:7
    ports:
      - "27018:27017"
    environment:
      MONGO_INITDB_ROOT_USERNAME: admin
      MONGO_INITDB_ROOT_PASSWORD: password
    volumes:
      - mongo_data:/data/db

  elasticsearch:
    image: elasticsearch:8.11.0
    ports:
      - "9201:9200"
      - "9301:9300"
    environment:
      - discovery.type=single-node
      - xpack.security.enabled=false
    volumes:
      - elastic_data:/usr/share/elasticsearch/data
    
volumes:
  postgres_data:
  redis_data:
  mongo_data:
  elastic_data:

# Network per isolamento
networks:
  default:
    driver: bridge
    ipam:
      config:
        - subnet: 172.20.0.0/16
```

#### GitHub Actions CI/CD
```yaml
# .github/workflows/ci-cd.yml
name: CI/CD Pipeline
on: [push, pull_request]

jobs:
  test-backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Test Backend
        run: |
          cd backend
          python -m pytest tests/ --cov=src/
  
  test-frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Test Frontend
        run: |
          cd frontend
          npm test -- --coverage
  
  deploy:
    needs: [test-backend, test-frontend]
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to Production
        run: |
          docker-compose up -d --build
```

#### Fase 1: Preparazione (1-2 settimane)
1. **Audit completo del codice esistente**
   ```bash
   # Script di pre-analisi (analyze-codebase.sh)
   #!/bin/bash
   echo "=== ANALISI CODEBASE C# ==="
   
   echo "Files totali C#:" 
   find . -name "*.cs" | wc -l
   
   echo -e "\n=== FILES DA MIGRARE ==="
   echo "Controllers (API):"
   find . -path "*/Controllers/*.cs" -not -path "*/bin/*" -not -path "*/obj/*" | sort
   
   echo -e "\nModels/Domain:"  
   find . -path "*/Models/*.cs" -o -path "*/Domain/*.cs" | grep -v blazor | sort
   
   echo -e "\nServices:"
   find . -path "*/Services/*.cs" -not -path "*blazor*" | sort
   
   echo -e "\nRepositories:"
   find . -name "*Repository*.cs" -not -path "*/bin/*" | sort
   
   echo -e "\n=== FILES DA IGNORARE ==="
   echo "Blazor components:"
   find . -name "*.razor" -o -name "*.razor.cs" | wc -l
   
   echo "Studio/Tools:"
   find . -path "*/studio/*" -o -path "*/source-codes/*" | wc -l
   
   echo "Build artifacts:"
   find . -path "*/bin/*" -o -path "*/obj/*" | wc -l
   ```

2. **Identificazione dipendenze critiche**
3. **Setup ambiente di sviluppo parallelo**
4. **Definizione metriche di successo**
5. **Training team su nuove tecnologie**

#### Fase 2: Migrazione Core (4-8 settimane)
1. **Backend**: Domain layer → Application → Infrastructure → API
2. **Frontend**: UI Components → Services/Hooks → Pages → State Management
3. Implementazione tests parallela
4. Setup CI/CD per nuovo stack

#### Fase 3: Testing & Ottimizzazione (2-4 settimane)
1. Test di integrazione completi
2. Performance testing e ottimizzazioni
3. Accessibility audit
4. Security review
5. Load testing

#### Fase 4: Deployment & Monitoring (1-2 settimane)
1. Deployment graduale (canary/blue-green)
2. Monitoring e alerting setup
3. Rollback procedures
4. Documentation aggiornata
5. Training utenti finali

### RISK MITIGATION
- **Feature parity**: Test automatizzati per ogni funzionalità
- **Performance regression**: Continuous monitoring e benchmarking
- **Data integrity**: Backup completi e migration scripts testati
- **Team adoption**: Training graduale e pair programming
- **Business continuity**: Deployment strategy a rischio zero

### TOOLS RACCOMANDATI
- **Project Management**: Linear/Jira per tracking progress
- **Code Quality**: SonarQube per analisi statica
- **Testing**: Jest, Pytest, Cypress per copertura completa
- **Monitoring**: Sentry, DataDog per error tracking
- **Performance**: Lighthouse, WebPageTest per metriche
- **Documentation**: Gitiles, Notion per knowledge base