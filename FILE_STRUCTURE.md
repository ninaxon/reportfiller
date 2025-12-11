# Project File Structure

Complete overview of all files in the Telegram Case Submission Bot project.

```
reportfiller/
│
├── 📱 Core Application (5 files, ~1,330 lines)
│   ├── bot.py                          (350 lines) Main Telegram bot with handlers
│   ├── config.py                       (80 lines)  Environment configuration
│   ├── parser.py                       (450 lines) Robust parsing logic
│   ├── sheets_manager.py               (400 lines) Google Sheets integration
│   └── health_check.py                 (50 lines)  HTTP health/stats endpoints
│
├── 🧪 Test Suite (2 files, ~650 lines, 70+ tests)
│   ├── tests/
│   │   ├── __init__.py                 (1 line)    Test package init
│   │   ├── test_parser.py              (450 lines) 60+ parser tests
│   │   └── test_sheets_manager.py      (200 lines) 10+ sheets tests
│
├── 📚 Documentation (6 files, ~3,200 lines)
│   ├── README.md                       (650 lines) Complete documentation
│   ├── QUICKSTART.md                   (150 lines) 5-minute setup guide
│   ├── TESTING.md                      (450 lines) Testing guide
│   ├── PROJECT_SUMMARY.md              (400 lines) Architecture overview
│   ├── DELIVERY.md                     (600 lines) Delivery package info
│   ├── CHECKLIST.md                    (400 lines) Deployment checklist
│   └── FILE_STRUCTURE.md               (this file) File structure reference
│
├── 🧪 Example Test Cases (4 files, ~800 lines, 64 scenarios)
│   ├── examples/
│   │   ├── accessorial_examples.txt    (300 lines) 22 accessorial scenarios
│   │   ├── rejection_examples.txt      (250 lines) 20 rejection scenarios
│   │   ├── not_our_trailer_examples.txt(250 lines) 22 trailer scenarios
│   │   └── telegram-bot.service        (30 lines)  Systemd service template
│
├── 🐳 Deployment Configuration (5 files)
│   ├── Dockerfile                      (30 lines)  Container definition
│   ├── docker-compose.yml              (60 lines)  Docker Compose config
│   ├── .env.example                    (20 lines)  Environment template
│   ├── .gitignore                      (50 lines)  Git ignore rules
│   └── requirements.txt                (12 lines)  Python dependencies
│
├── 🔧 Scripts (2 files)
│   ├── scripts/
│   │   ├── run.sh                      (40 lines)  Local run script
│   │   └── migrate_schema.sh           (60 lines)  Schema migration script
│
└── ⚙️ Configuration (1 file)
    └── pytest.ini                      (15 lines)  Test configuration

───────────────────────────────────────────────────────────────────
Total: 26 files
Code: ~2,500 lines (Python)
Tests: ~650 lines (70+ tests)
Docs: ~3,200 lines (Markdown)
Examples: ~800 lines (64 scenarios)
Config: ~200 lines (YAML, Shell, etc.)
───────────────────────────────────────────────────────────────────
Grand Total: ~7,350 lines
```

## File Details

### Core Application Files

| File | Size | Purpose | Key Functions |
|------|------|---------|---------------|
| `bot.py` | 350 lines | Telegram bot | Command handlers, conversation flow, error handling |
| `config.py` | 80 lines | Configuration | Env var loading, validation, service account setup |
| `parser.py` | 450 lines | Parsing | Split blocks, normalize fields, validate, parse dates |
| `sheets_manager.py` | 400 lines | Sheets API | UUID generation, deduplication, row insertion, schema |
| `health_check.py` | 50 lines | Monitoring | Health endpoint, statistics endpoint |

### Test Files

| File | Tests | Purpose |
|------|-------|---------|
| `test_parser.py` | 60+ | Parser logic, date handling, field normalization, edge cases |
| `test_sheets_manager.py` | 10+ | UUID computation, deduplication, row preparation, schema |

### Documentation Files

| File | Pages | Target Audience |
|------|-------|-----------------|
| `README.md` | ~15 | Everyone - complete reference |
| `QUICKSTART.md` | ~3 | New users - rapid setup |
| `TESTING.md` | ~10 | Developers - testing guide |
| `PROJECT_SUMMARY.md` | ~9 | Technical leads - architecture |
| `DELIVERY.md` | ~13 | Stakeholders - delivery package |
| `CHECKLIST.md` | ~9 | Operators - deployment verification |
| `FILE_STRUCTURE.md` | ~3 | Developers - project navigation |

### Example Test Case Files

| File | Scenarios | Purpose |
|------|-----------|---------|
| `accessorial_examples.txt` | 22 | Accessorial format variations, edge cases, errors |
| `rejection_examples.txt` | 20 | Rejection format variations, edge cases, errors |
| `not_our_trailer_examples.txt` | 22 | Trailer format variations, edge cases, errors |
| `telegram-bot.service` | 1 | Systemd service configuration template |

### Deployment Files

| File | Purpose | Used By |
|------|---------|---------|
| `Dockerfile` | Container image definition | Docker build |
| `docker-compose.yml` | Multi-container orchestration | Docker Compose |
| `.env.example` | Environment variable template | Configuration |
| `.gitignore` | Git exclusion rules | Version control |
| `requirements.txt` | Python dependencies | pip install |

### Script Files

| File | Purpose | Usage |
|------|---------|-------|
| `run.sh` | Start bot locally | `./scripts/run.sh` |
| `migrate_schema.sh` | Verify/update sheet schemas | `./scripts/migrate_schema.sh` |

### Configuration Files

| File | Purpose |
|------|---------|
| `pytest.ini` | Test framework configuration |

## File Dependencies

### Import Graph

```
bot.py
├── imports config.py
├── imports parser.py (CaseType, parse_message, ParseError)
├── imports sheets_manager.py (SheetsManager)
└── imports health_check.py (start_health_server)

sheets_manager.py
├── imports config.py (Config)
└── imports parser.py (get_column_schema, normalize_datetime_to_utc, etc.)

parser.py
└── (no internal dependencies)

config.py
└── (no internal dependencies)

health_check.py
├── imports config.py (Config)
└── receives sheets_manager instance at runtime

test_parser.py
└── imports parser.py (all functions)

test_sheets_manager.py
├── imports sheets_manager.py (SheetsManager)
└── imports parser.py (CaseType)
```

### External Dependencies (requirements.txt)

```
python-telegram-bot==21.0.1     # Telegram API
gspread==6.1.2                  # Google Sheets API
google-auth==2.35.0             # Google authentication
google-auth-oauthlib==1.2.1     # OAuth support
google-auth-httplib2==0.2.0     # HTTP transport
python-dateutil==2.9.0          # Date parsing
pytz==2024.2                    # Timezone handling
pytest==8.3.3                   # Testing framework
pytest-asyncio==0.24.0          # Async test support
pytest-mock==3.14.0             # Mocking support
flask==3.0.3                    # Health check server
python-dotenv==1.0.1            # .env file loading
```

## File Size Summary

### By Category

| Category | Files | Lines | Percentage |
|----------|-------|-------|------------|
| Python Code | 5 | 1,330 | 18.1% |
| Python Tests | 2 | 650 | 8.8% |
| Documentation | 7 | 3,200 | 43.5% |
| Examples | 4 | 800 | 10.9% |
| Configuration | 8 | 200 | 2.7% |
| **Total** | **26** | **~7,350** | **100%** |

### By Type

| Type | Files | Lines |
|------|-------|-------|
| Python (.py) | 7 | 1,980 |
| Markdown (.md) | 7 | 3,200 |
| Text (.txt) | 3 | 800 |
| YAML (.yml) | 2 | 90 |
| Shell (.sh) | 2 | 100 |
| Other | 5 | 180 |

## Lines of Code by Module

### Production Code

```
sheets_manager.py   ████████████████████ 400 lines (30.1%)
parser.py          ██████████████████   450 lines (33.8%)
bot.py             ██████████████       350 lines (26.3%)
config.py          ███                   80 lines (6.0%)
health_check.py    ██                    50 lines (3.8%)
                   ═══════════════════════════════════
                   Total: 1,330 lines
```

### Test Code

```
test_parser.py         █████████████████ 450 lines (69.2%)
test_sheets_manager.py ████████          200 lines (30.8%)
                       ═════════════════════════════
                       Total: 650 lines
```

### Documentation

```
README.md          ████████████      650 lines (20.3%)
DELIVERY.md        ███████████       600 lines (18.8%)
TESTING.md         ███████████       450 lines (14.1%)
PROJECT_SUMMARY.md ████████          400 lines (12.5%)
CHECKLIST.md       ████████          400 lines (12.5%)
QUICKSTART.md      ███               150 lines (4.7%)
FILE_STRUCTURE.md  ███               150 lines (4.7%)
                   ═══════════════════════════════════
                   Total: 3,200 lines
```

## Quick File Reference

### To read first:
1. [QUICKSTART.md](QUICKSTART.md) - Get started in 5 minutes
2. [README.md](README.md) - Complete documentation
3. [CHECKLIST.md](CHECKLIST.md) - Verify your deployment

### For development:
1. [bot.py](bot.py) - Telegram command handlers
2. [parser.py](parser.py) - Parsing logic
3. [sheets_manager.py](sheets_manager.py) - Google Sheets integration

### For testing:
1. [tests/test_parser.py](tests/test_parser.py) - Parser tests
2. [tests/test_sheets_manager.py](tests/test_sheets_manager.py) - Sheets tests
3. [TESTING.md](TESTING.md) - Testing guide
4. [examples/](examples/) - Test scenarios

### For deployment:
1. [Dockerfile](Dockerfile) - Container definition
2. [docker-compose.yml](docker-compose.yml) - Compose config
3. [.env.example](.env.example) - Environment template
4. [scripts/run.sh](scripts/run.sh) - Run locally

### For reference:
1. [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - Architecture
2. [DELIVERY.md](DELIVERY.md) - Delivery info
3. [FILE_STRUCTURE.md](FILE_STRUCTURE.md) - This file

## File Creation Order

The files were created in this logical order:

1. **Configuration** (config.py, .env.example)
2. **Core Logic** (parser.py, sheets_manager.py)
3. **Bot Handler** (bot.py)
4. **Health Monitoring** (health_check.py)
5. **Tests** (test_parser.py, test_sheets_manager.py)
6. **Deployment** (Dockerfile, docker-compose.yml)
7. **Scripts** (run.sh, migrate_schema.sh)
8. **Documentation** (README.md, QUICKSTART.md, etc.)
9. **Examples** (accessorial_examples.txt, etc.)
10. **Supporting Files** (.gitignore, pytest.ini, etc.)

This order ensures dependencies are created before dependents.

## File Modification Frequency

### High (modify often):
- `.env` - Per-deployment configuration
- `examples/*.txt` - Add new test cases

### Medium (modify occasionally):
- `bot.py` - Add new commands
- `parser.py` - Add new field mappings
- `sheets_manager.py` - Add new case types
- `tests/*.py` - Add new tests

### Low (rarely modify):
- `config.py` - Core configuration logic
- `health_check.py` - Monitoring endpoints
- `Dockerfile` - Container definition
- `docker-compose.yml` - Orchestration

### Never (reference only):
- `README.md` - Documentation
- `*.md` - Guides and references
- `requirements.txt` - Dependencies (unless upgrading)

## Finding Files Quickly

### By Purpose

**"I want to understand how parsing works"**
→ Read [parser.py](parser.py) lines 1-450

**"I want to see test examples"**
→ Browse [examples/](examples/) directory

**"I want to deploy quickly"**
→ Follow [QUICKSTART.md](QUICKSTART.md)

**"I want to add a new case type"**
→ See [README.md](README.md) "Adding New Case Types" section
→ Modify [parser.py](parser.py), [bot.py](bot.py)

**"I want to run tests"**
→ Run `pytest` or see [TESTING.md](TESTING.md)

**"I want to understand architecture"**
→ Read [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)

## File Ownership (Recommended)

For team collaboration:

| File(s) | Owner Role | Responsibility |
|---------|-----------|----------------|
| `bot.py` | Backend Dev | Bot commands, conversation flow |
| `parser.py` | Backend Dev | Parsing logic, validation |
| `sheets_manager.py` | Backend Dev | Google Sheets integration |
| `config.py` | DevOps | Configuration management |
| `health_check.py` | DevOps | Monitoring |
| `tests/*.py` | QA/Dev | Test maintenance |
| `*.md` | Tech Writer | Documentation |
| `examples/*.txt` | QA | Test scenarios |
| `Dockerfile` | DevOps | Container definition |
| `docker-compose.yml` | DevOps | Orchestration |
| `.env` | Ops | Secrets management |

## Summary

The project is well-organized with:
- ✅ Clear separation of concerns (config, parsing, sheets, bot)
- ✅ Comprehensive test coverage (70+ tests)
- ✅ Extensive documentation (7 guides)
- ✅ Abundant examples (64 test scenarios)
- ✅ Multiple deployment options (Docker, local, systemd)
- ✅ Production-ready configuration

All 26 files serve a clear purpose and are essential to the complete solution.
