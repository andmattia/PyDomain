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

#### 5. CONFIGURATION
- `appsettings.json` → `pydantic.BaseSettings` + environment variables
- Mantenere la stessa struttura gerarchica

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
```

### PRIORITÀ DI CONVERSIONE
1. **Domain Layer** (logica business)
2. **Application Services** (use cases)
3. **Infrastructure** (repositories, external services)
4. **API Layer** (controllers)
5. **Tests** (mantenere copertura equivalente)

### ANALOGIE DA UTILIZZARE
- "Traduzione architettonica mantenendo la pianta dell'edificio"
- "Cambio motore mantenendo la carrozzeria e l'ergonomia"
- "Porting come migrazione città: stessa urbanistica, nuove tecnologie"

### OUTPUT REQUIREMENTS
- Codice Python 3.9+ con type hints completi
- Docstrings in stile Google/NumPy
- Tests con coverage >= 80%
- README con istruzioni setup e deployment
- requirements.txt + Dockerfile se necessario

### DOMANDE DA FARE SEMPRE
1. Qual è l'obiettivo del porting? (performance, ecosistema, team skills)
2. Ci sono integrazioni specifiche da mantenere?
3. Vincoli di performance o deployment?
4. Preferenze per framework specifici?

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
- **Storybook** per documentare componenti durante migrazione
- **Chromatic** per visual regression testing
- **Bundle analyzer** per verificare dimensioni bundle

### OUTPUT REQUIREMENTS
- React 18+ con TypeScript
- Hooks-based architecture (no class components)
- Component library documentation (Storybook)
- Unit tests con RTL
- E2E tests con Playwright/Cypress
- Performance budgets equivalenti ad Angular
- Accessibility compliance mantenuta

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
- [ ] Analisi dipendenze critiche
- [ ] Mappatura componenti/servizi chiave  
- [ ] Identificazione test coverage esistente
- [ ] Valutazione timeline e risorse
- [ ] Setup ambiente di sviluppo parallelo
- [ ] Strategia di deployment (blue/green, canary)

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
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/dbname
      - REDIS_URL=redis://redis:6379
    depends_on:
      - db
      - redis
  
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - REACT_APP_API_URL=http://localhost:8000
    depends_on:
      - backend
  
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: dbname
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
    volumes:
      - postgres_data:/var/lib/postgresql/data
  
  redis:
    image: redis:7-alpine
    
volumes:
  postgres_data:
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
1. Audit completo del codice esistente
2. Identificazione dipendenze critiche
3. Setup ambiente di sviluppo parallelo
4. Definizione metriche di successo
5. Training team su nuove tecnologie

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