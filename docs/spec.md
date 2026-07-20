# TYNEX Agent Swarm — Texnik Spesifikatsiya

## 1. Loyiha Haqida

TYNEX Agent Swarm — Telegram-bot orqali boshqariladigan, 15 ixtisoslashgan agentdan iborat ko'p providerli AI agent swarm tizimi. Har bir agent muayyan vazifaga ixtisoslashgan bo'lib, Orchestrator Agent ularni muvofiqlashtiradi.

**Maqsad:** Foydalanuvchi Telegram orqali tabiiy tilda buyruq beradi, swarm agents vazifani bajaradi va natijani qaytaradi.

---

## 2. Arxitektura (Clean Architecture)

### 2.1 Layering

```
┌─────────────────────────────────────────────┐
│              Presentation Layer              │
│  Telegram Bot (python-telegram-bot)          │
│  CLI Interface                               │
├─────────────────────────────────────────────┤
│              Application Layer               │
│  Orchestrator Agent                          │
│  Swarm Manager                               │
│  Task Scheduler                              │
│  Conversation Manager                        │
├─────────────────────────────────────────────┤
│              Domain Layer                    │
│  Agent abstraksiyalari                       │
│  Task model                                  │
│  Chat model                                  │
│  Provider abstraksiyalari                    │
│  Agent Protocol/interfaces                   │
├─────────────────────────────────────────────┤
│              Infrastructure Layer            │
│  Provider integrations (Groq, Cloudflare,    │
│    Copilot)                                  │
│  File I/O                                    │
│  Chat Storage (SQLite/JSON)                  │
│  PROGRESS.md checkpointing                   │
│  Logging                                     │
└─────────────────────────────────────────────┘
```

### 2.2 Prinsiplar
- **Dependency Inversion**: Yuqori layer pastki layer'ga emas, abstraksiyaga bog'lanadi.
- **Separation of Concerns**: Har bir qatlam faqat o'z vazifasi bilan shug'ullanadi.
- **Testability**: Har bir qatlam alohida test qilinishi mumkin.

---

## 3. 15 Agent Roli

| # | Agent | Vazifasi | Provider Priority |
|---|-------|----------|-------------------|
| 1 | **Orchestrator** | Swarm'ni boshqarish, task taqsimlash, natijalarni yig'ish | Groq > Cloudflare > Copilot |
| 2 | **Code Generator** | Yangi kod yozish, refactoring | Groq |
| 3 | **Code Reviewer** | Kodni tekshirish, optimizatsiya tavsiyalari | Groq |
| 4 | **Debug Agent** | Xatoliklarni tahlil qilish va tuzatish | Cloudflare |
| 5 | **Test Agent** | Unit/integration test yozish | Groq |
| 6 | **Documenter** | Kod dokumentatsiyasini yaratish | Cloudflare |
| 7 | **Security Auditor** | Xavfsizlik tekshiruvi | Groq |
| 8 | **Architecture Advisor** | Arxitektura bo'yicha maslahat | Groq |
| 9 | **DevOps Agent** | CI/CD, deployment skriptlari | Cloudflare |
| 10 | **Data Analyst** | Ma'lumotlarni tahlil qilish | Cloudflare |
| 11 | **UI/UX Advisor** | Interfeys bo'yicha tavsiyalar | Cloudflare |
| 12 | **Research Agent** | Texnik tadqiqot, yangi texnologiyalar | Groq |
| 13 | **Integration Agent** | API integratsiyalari | Groq |
| 14 | **Performance Agent** | Performans profiling va optimizatsiya | Cloudflare |
| 15 | **Meta Agent** | Swarm monitoring, o'z-o'zini tahlil | Copilot |

### 3.1 Agent Interfeysi (Domain Layer)

```python
class AgentProtocol(ABC):
    name: str
    description: str
    provider: ProviderType

    @abstractmethod
    async def process(self, task: Task) -> TaskResult: ...
    @abstractmethod
    async def can_handle(self, task: Task) -> bool: ...
```

---

## 4. Provider Sozlamalari

### 4.1 Groq (Primary)
- **Model**: llama-3.3-70b-versatile (yoki mixtral-8x7b)
- **API**: groq-sdk
- **Rate Limit**: 30 req/min (free tier)
- **Use**: Kod generatsiyasi, murakkab tahlil

### 4.2 Cloudflare Workers AI (Secondary)
- **Model**: @cf/meta/llama-2-7b-chat-int8 (yoki @cf/mistral/mistral-7b-instruct)
- **API**: cloudflare-ai-sdk / REST
- **Rate Limit**: 100 req/min (free tier)
- **Use**: Oddiy tahlil, dokumentatsiya

### 4.3 GitHub Copilot (Fallback/Tertiary)
- **Model**: GPT-4o (Copilot API orqali)
- **API**: github-copilot-api
- **Rate Limit**: API limitlari
- **Use**: Meta-agent, monitoring

### 4.4 Provider Abstraction

```python
class ProviderProtocol(ABC):
    @abstractmethod
    async def generate(self, prompt: str, context: dict) -> ProviderResponse: ...
    @abstractmethod
    async def is_available(self) -> bool: ...
    @property
    def priority(self) -> int: ...

class ProviderManager:
    """Provider'larni prioritet bo'yicha boshqaradi.
       Agar yuqori prioritet provider ishlamasa, keyingisiga o'tadi."""
    async def get_best_available(self) -> ProviderProtocol: ...
    async def generate_with_fallback(self, prompt: str) -> ProviderResponse: ...
```

---

## 5. Telegram Integratsiyasi

### 5.1 Bot Sozlamalari
- **Library**: python-telegram-bot v20+
- **Token**: .env faylida `TELEGRAM_BOT_TOKEN`
- **Chat ID**: .env faylida `TELEGRAM_CHAT_ID`
- **Commands:
  - `/start` — boshlash
  - `/ask <query>` — savol berish
  - `/agent <name> <query>` — ma'lum agentga murojaat
  - `/status` — swarm holati
  - `/stop` — joriy taskni to'xtatish
  - `/resume` — to'xtatilgan taskni davom ettirish
  - `/history` — chat tarixi
  - `/clear` — chatni tozalash
  - `/help` — yordam

### 5.2 Xabar Oqimi
```
User -> Telegram Bot -> Orchestrator Agent -> Swarm Manager
  -> Agent(s) process task -> Orchestrator aggregates -> Telegram Bot -> User
```

---

## 6. File I/O Tizimi

### 6.1 Ishchi Fayllar
- Barcha fayllar `workspace/` katalogida saqlanadi.
- Agentlar fayl yaratish/o'qish/yozish/o'chirish huquqiga ega.
- **Write**: `workspace/<agent_name>/<filename>`
- **Read**: Istalgan workspace faylidan o'qish mumkin.
- **Log**: Har bir operatsiya `workspace/logs/` ga yoziladi.

### 6.2 Xavfsizlik
- Agentlar faqat `workspace/` ichida ishlaydi.
- Tashqi fayllarga kirish taqiqlanadi.
- Fayl o'lcham cheklovi: 10MB.

---

## 7. Chat Saqlash

### 7.1 Storage Backend
- **Primary**: SQLite (`data/chat_history.db`)
- **Fallback**: JSON fayl (`data/chat_history.json`)
- **Jadval**: `conversations(id, user_id, message, role, timestamp, metadata)`

### 7.2 Storaj Strategiyasi
- Har bir xabar saqlanadi.
- So'nggi 100 ta xabar context uchun yuklanadi.
- `/clear` buyrug'i bilan tozalanadi.

---

## 8. To'xtatish/Yo'qish (Stop/Resume)

### 8.1 Stop Protocol
1. Foydalanuvchi `/stop` yuboradi.
2. Orchestrator agentga `cancel` signal yuboradi.
3. Agent joriy ishini `workspace/checkpoints/<task_id>.json` ga saqlaydi.
4. Holat `HALTED` ga o'zgaradi.

### 8.2 Resume Protocol
1. Foydalanuvchi `/resume` yuboradi.
2. Orchestrator checkpoint faylini o'qiydi.
3. Agent ishni qolgan joyidan davom ettiradi.

---

## 9. PROGRESS.md Checkpointing

Har bir muhim bosqichda `docs/PROGRESS.md` yangilanadi:

```markdown
# PROGRESS

## Faza 1 — Asosiy Framework
- [x] Loyiha strukturasi yaratildi
- [x] Provider abstraksiyasi yozildi
- [ ] Telegram bot integratsiyasi
- [ ] 15 agent roli yozildi
```

Checkpointlar:
- Har bir faza tugaganda
- Har bir muhim funksiya qo'shilganda
- Har qanday migratsiyadan oldin

---

## 10. Self-Verification Protocol

Har bir agent o'z ishini bajarishdan oldin va keyin tekshiruvdan o'tadi:

```python
class SelfVerificationProtocol:
    @abstractmethod
    async def verify_input(self, task: Task) -> bool:
        """Task kirish ma'lumotlarini tekshirish"""
        pass

    @abstractmethod
    async def verify_output(self, result: TaskResult) -> bool:
        """Natijani tekshirish (syntax, logic, security)"""
        pass

    @abstractmethod
    async def self_correct(self, error: VerificationError) -> TaskResult:
        """Xatoni o'z-o'zini tuzatish"""
        pass
```

Har bir agent:
1. Taskni qabul qiladi → `verify_input`
2. Ishni bajaradi
3. Natijani tekshiradi → `verify_output`
4. Agar xato bo'lsa → `self_correct`
5. Natijani qaytaradi

---

## 11. Deployment (6GB RAM)

### 11.1 Minimal Talablar
- **RAM**: 6 GB
- **CPU**: 2+ cores
- **Disk**: 20 GB SSD
- **OS**: Ubuntu 22.04 / Termux (Android)
- **Python**: 3.11+

### 11.2 Concurrency Limit
- Maksimal parallel agent: 3 ta
- Queue tizimi: asyncio.Queue
- Rate limiter: 30 req/min global

### 11.3 Telefonda Ishga Tushirish (Termux)
```bash
pkg install python git
pip install -r requirements.txt
python main.py
```

---

## 12. Texnologik Stack

| Komponent | Texnologiya |
|-----------|-------------|
| Til | Python 3.11+ |
| Bot | python-telegram-bot |
| Async | asyncio + anyio |
| Provider Groq | groq-sdk |
| Provider Cloudflare | httpx + REST |
| Provider Copilot | github-copilot-api |
| Database | SQLite (aiosqlite) |
| Config | python-dotenv |
| Logging | loguru |
| Testing | pytest + pytest-asyncio |

---

## 13. Loyiha Strukturasi

```
tynex-agent-swarm/
├── docs/
│   ├── spec.md              # Ushbu fayl
│   ├── master-prompt.md     # Master system prompt
│   └── PROGRESS.md          # Checkpoint file
├── src/
│   ├── __init__.py
│   ├── main.py              # Entry point
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── agent.py         # AgentProtocol abstraksiyasi
│   │   ├── task.py           # Task/TaskResult modellari
│   │   ├── chat.py           # Chat modellari
│   │   └── provider.py      # ProviderProtocol abstraksiyasi
│   ├── application/
│   │   ├── __init__.py
│   │   ├── orchestrator.py   # Orchestrator Agent
│   │   ├── swarm_manager.py  # Swarm Manager
│   │   └── conversation.py   # Conversation Manager
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   ├── providers/
│   │   │   ├── __init__.py
│   │   │   ├── base.py       # BaseProvider
│   │   │   ├── groq_provider.py
│   │   │   ├── cloudflare_provider.py
│   │   │   └── copilot_provider.py
│   │   ├── storage/
│   │   │   ├── __init__.py
│   │   │   ├── sqlite_storage.py
│   │   │   └── file_storage.py
│   │   ├── file_io/
│   │   │   ├── __init__.py
│   │   │   └── workspace_manager.py
│   │   ├── checkpoint/
│   │   │   ├── __init__.py
│   │   │   └── checkpoint_manager.py
│   │   └── logging/
│   │       ├── __init__.py
│   │       └── logger.py
│   ├── presentation/
│   │   ├── __init__.py
│   │   ├── telegram_bot.py
│   │   └── cli.py
│   └── agents/
│       ├── __init__.py
│       ├── base_agent.py    # BaseAgent (AgentProtocol implementatsiyasi)
│       ├── code_generator.py
│       ├── code_reviewer.py
│       ├── debug_agent.py
│       ├── test_agent.py
│       ├── documenter.py
│       ├── security_auditor.py
│       ├── architecture_advisor.py
│       ├── devops_agent.py
│       ├── data_analyst.py
│       ├── ui_ux_advisor.py
│       ├── research_agent.py
│       ├── integration_agent.py
│       ├── performance_agent.py
│       └── meta_agent.py
├── workspace/
│   ├── logs/
│   └── checkpoints/
├── data/
│   └── chat_history.db
├── tests/
│   ├── __init__.py
│   ├── test_domain.py
│   ├── test_application.py
│   ├── test_infrastructure.py
│   └── test_agents.py
├── .env
├── requirements.txt
├── README.md
└── main.py
```
