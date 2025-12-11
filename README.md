# Telegram Case Submission Bot

A production-ready Telegram bot that allows supervisors to submit case data (Accessorial, Rejection, and Not Our Trailer) directly from Telegram group chats into Google Sheets with automatic validation, deduplication, and audit logging.

## Features

- **Three Case Types**: Support for Accessorial, Rejection, and Not Our Trailer cases
- **Multi-Case Submission**: Submit multiple cases in a single message
- **Robust Parsing**: Handles field variations, multiple date formats, and minor typos
- **Automatic Deduplication**: Prevents duplicate submissions using stable UUID generation
- **Audit Trail**: Tracks submitter, timestamp, and raw input for every case
- **Validation**: Validates required fields and normalizes data formats
- **Timezone Handling**: Converts timestamps to UTC and local timezone for display
- **Docker Support**: Ready for containerized deployment
- **Health Check Endpoint**: Built-in HTTP endpoint for monitoring
- **Admin Commands**: Schema verification and updates

## Architecture

```
telegram-case-bot/
├── bot.py                    # Main Telegram bot with command handlers
├── parser.py                 # Robust parsing logic for case data
├── sheets_manager.py         # Google Sheets integration with idempotency
├── config.py                 # Environment-based configuration
├── health_check.py           # Optional HTTP health check server
├── requirements.txt          # Python dependencies
├── Dockerfile               # Container definition
├── docker-compose.yml       # Docker Compose configuration
├── .env.example            # Example environment variables
├── scripts/
│   ├── run.sh              # Local run script
│   └── migrate_schema.sh   # Schema migration script
├── tests/
│   ├── test_parser.py      # Parser unit tests
│   └── test_sheets_manager.py  # Sheets manager tests
└── README.md               # This file
```

## Prerequisites

- Python 3.11+
- Telegram Bot Token (from [@BotFather](https://t.me/botfather))
- Google Cloud Service Account with Sheets API access
- Google Spreadsheet ID

## Setup Guide

### 1. Create Telegram Bot

1. Open Telegram and search for [@BotFather](https://t.me/botfather)
2. Send `/newbot` and follow the prompts
3. Save the bot token (format: `123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11`)
4. Get your Telegram User ID:
   - Message [@userinfobot](https://t.me/userinfobot) to get your user ID
   - Add admin user IDs to `TELEGRAM_ADMIN_IDS` (comma-separated)

### 2. Create Google Service Account

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Google Sheets API:
   - Navigate to "APIs & Services" > "Library"
   - Search for "Google Sheets API"
   - Click "Enable"
4. Create a service account:
   - Navigate to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "Service Account"
   - Fill in the service account details
   - Click "Create and Continue"
5. Create and download the JSON key:
   - Click on the created service account
   - Go to "Keys" tab
   - Click "Add Key" > "Create new key"
   - Choose JSON format
   - Save the downloaded file as `credentials/service-account.json`

**Required OAuth Scopes:**
- `https://www.googleapis.com/auth/spreadsheets` (read/write sheets)
- `https://www.googleapis.com/auth/drive.file` (access specific files)

### 3. Create Google Spreadsheet

1. Create a new Google Spreadsheet or use an existing one
2. Share the spreadsheet with the service account email:
   - Open the spreadsheet
   - Click "Share"
   - Add the service account email (found in the JSON file: `client_email`)
   - Give "Editor" permissions
3. Copy the Spreadsheet ID from the URL:
   - URL format: `https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/edit`
   - Copy the `SPREADSHEET_ID` part

The bot will automatically create these worksheets:
- `accessorial` - For accessorial cases
- `rejection` - For rejection cases
- `not_our_trailer` - For not-our-trailer cases
- `duplicates` - For tracking duplicate submissions

### 4. Configure Environment Variables

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and fill in your values:
   ```env
   # Telegram Bot Configuration
   TELEGRAM_BOT_TOKEN=your_bot_token_here
   TELEGRAM_ADMIN_IDS=123456789,987654321

   # Google Sheets Configuration
   GOOGLE_SHEETS_SPREADSHEET_ID=your_spreadsheet_id_here
   GOOGLE_SERVICE_ACCOUNT_FILE=./credentials/service-account.json

   # Timezone for local time display
   LOCAL_TIMEZONE=America/Chicago

   # Processing limits
   MAX_CASES_PER_MESSAGE=200

   # Health check server
   HEALTH_CHECK_ENABLED=true
   HEALTH_CHECK_PORT=8080

   # Logging level
   LOG_LEVEL=INFO
   ```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

## Running the Bot

### Option 1: Local Development

```bash
# Make scripts executable
chmod +x scripts/*.sh

# Run the bot
./scripts/run.sh
```

Or directly with Python:
```bash
python bot.py
```

### Option 2: Docker

```bash
# Build and run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f

# Stop the bot
docker-compose down
```

### Option 3: Docker (manual)

```bash
# Build the image
docker build -t telegram-case-bot .

# Run the container
docker run -d \
  --name telegram-case-bot \
  --env-file .env \
  -v $(pwd)/credentials:/app/credentials:ro \
  -p 8080:8080 \
  telegram-case-bot

# View logs
docker logs -f telegram-case-bot
```

## Usage

### Available Commands

- `/start` - Welcome message and command list
- `/help` - Detailed help with format examples
- `/accessorial` - Submit accessorial cases
- `/rejection` - Submit rejection cases
- `/not_our_trailer` - Submit not-our-trailer cases
- `/sync_schema` - (Admin only) Verify and update sheet schemas
- `/cancel` - Cancel current submission

### Submitting Cases

#### Single Case Example

1. Type `/accessorial` in the Telegram group
2. Reply with your case data:

```
TEAM: QC-West
BRANCH: Dallas
DSP: SuperDSP
BROKER: FastBroker
Load number: 12345
DRIVER: John Doe
LANE: TX->NY
XTRA PAY: yes
ACTION: Pickup delay
AMOUNT: 150.00
Started date: 2025-12-05 09:30
Last updated date: 2025-12-05 10:00
NOTES: Waited 2 hours
Closed By: Supervisor1
QC Name: Niginaxon
```

#### Multiple Cases Example

Separate cases with a blank line or `---`:

```
TEAM: QC-West
Load number: 12345
DRIVER: John Doe
ACTION: Pickup delay
AMOUNT: 150.00

---

TEAM: QC-East
Load number: 12346
DRIVER: Jane Roe
ACTION: Fuel stop
AMOUNT: 75.00
```

### Case Format Reference

#### Accessorial Format

**Required Fields:** Load number, Driver, Action

```
TEAM: [text]
BRANCH: [text]
DSP: [text]
BROKER: [text]
Load number: [text/number]
DRIVER: [text]
LANE: [text]
XTRA PAY: [yes/no]
ACTION: [text]
AMOUNT: [number]
Started date: [date/datetime]
Last updated date: [date/datetime]
NOTES: [text]
Closed By: [text]
QC Name: [text]
```

#### Rejection Format

**Required Fields:** Load ID, Driver, Status

```
OPS: [text]
DSP: [text]
BROKER: [text]
LOAD ID: [text/number]
DRIVER: [text]
DRV TYPE: [text]
STATUS: [text]
REASON: [text]
TIMESTAMP: [date/datetime]
PU APPT: [date/datetime]
```

#### Not Our Trailer Format

**Required Fields:** Load number, Driver, Trailer number

```
Team: [text]
Branch OPS: [text]
DSP: [text]
Load number: [text/number]
Driver: [text]
Trailer owner: [text]
Trailer number: [text]
Drop Location: [text]
Drop Date: [date/datetime]
Status: [text]
```

### Parsing Features

- **Field Order**: Fields can be in any order
- **Case Insensitive**: Field names are case-insensitive
- **Field Variations**: Accepts variations like "Load number" / "Load ID" / "LOAD_ID"
- **Date Formats**: Supports ISO (2025-12-05), US (12/05/2025), natural language (Jan 2 2025)
- **Multiple Separators**: Use blank lines, `---`, or multiple blank lines to separate cases
- **Whitespace Tolerant**: Extra spaces and blank lines are handled gracefully

## Schema Management

### Verify Schemas

Run the schema migration script to verify and update sheet headers:

```bash
./scripts/migrate_schema.sh
```

Or use the Telegram command (admin only):
```
/sync_schema
```

### Manual Schema Setup

If you prefer to create sheets manually, each sheet should have these columns:

#### Accessorial Sheet Columns
```
RowUUID, Team, Branch, DSP, Broker, LoadNumber, Driver, Lane, XtraPay, Action, Amount,
StartedDate, StartedDateLocal, LastUpdatedDate, LastUpdatedDateLocal, Notes, ClosedBy,
QCName, SubmittedByTelegramID, SubmittedByName, TelegramChatID, TelegramMessageID,
ProcessedAtUTC, ProcessedAtLocal, DuplicateOfRowUUID, RawText
```

#### Rejection Sheet Columns
```
RowUUID, OPS, DSP, Broker, LoadID, Driver, DrvType, Status, Reason, Timestamp,
TimestampLocal, PUAppt, PUApptLocal, SubmittedByTelegramID, SubmittedByName,
TelegramChatID, TelegramMessageID, ProcessedAtUTC, ProcessedAtLocal,
DuplicateOfRowUUID, RawText
```

#### Not Our Trailer Sheet Columns
```
RowUUID, Team, BranchOPS, DSP, LoadNumber, Driver, TrailerOwner, TrailerNumber,
DropLocation, DropDate, DropDateLocal, Status, SubmittedByTelegramID, SubmittedByName,
TelegramChatID, TelegramMessageID, ProcessedAtUTC, ProcessedAtLocal,
DuplicateOfRowUUID, RawText
```

#### Duplicates Sheet Columns
```
DuplicateRowUUID, OriginalRowUUID, CaseType, DetectedAtUTC, DetectedAtLocal,
SubmittedByTelegramID, SubmittedByName, TelegramMessageID, RawText
```

## Testing

### Run Unit Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-mock

# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_parser.py

# Run with verbose output
pytest -v
```

### Test Coverage

The test suite includes:
- Message splitting and block detection (10+ tests)
- Field name normalization (6+ tests)
- Date/time parsing (6+ tests)
- Field value parsing (9+ tests)
- Case block parsing (8+ tests)
- Multi-case message parsing (6+ tests)
- Datetime normalization and timezone conversion (5+ tests)
- UUID computation and deduplication (4+ tests)
- Row data preparation (2+ tests)
- Schema verification (2+ tests)
- Real-world examples from specification (2+ tests)

### Manual Integration Testing

1. Start the bot locally
2. Add the bot to a Telegram group
3. Test each command with various inputs:

**Test Case 1: Single valid case**
```
/accessorial
Load number: TEST-001
DRIVER: Test Driver
ACTION: Test Action
```

**Test Case 2: Multiple cases**
```
/accessorial
Load number: TEST-002
DRIVER: Driver A
ACTION: Action A
---
Load number: TEST-003
DRIVER: Driver B
ACTION: Action B
```

**Test Case 3: Missing required field**
```
/rejection
LOAD ID: TEST-004
STATUS: Rejected
```
(Missing DRIVER - should report error)

**Test Case 4: Duplicate submission**
Submit the same case twice - second submission should be detected as duplicate

**Test Case 5: Various date formats**
```
/accessorial
Load number: TEST-005
DRIVER: Test
ACTION: Test
Started date: 2025-12-05 09:30
---
Load number: TEST-006
DRIVER: Test
ACTION: Test
Started date: 12/05/2025 09:30 AM
```

## Deployment

### Production Deployment Checklist

- [ ] Set strong environment variables (never commit `.env`)
- [ ] Restrict admin access (`TELEGRAM_ADMIN_IDS`)
- [ ] Use read-only volume mounts for credentials
- [ ] Enable health check endpoint
- [ ] Set up log rotation (configured in `docker-compose.yml`)
- [ ] Configure resource limits (CPU/memory)
- [ ] Set up monitoring and alerts
- [ ] Test backup and restore procedures
- [ ] Document incident response procedures

### Systemd Service (Linux)

Create `/etc/systemd/system/telegram-bot.service`:

```ini
[Unit]
Description=Telegram Case Submission Bot
After=network.target

[Service]
Type=simple
User=telegram-bot
WorkingDirectory=/opt/telegram-bot
EnvironmentFile=/opt/telegram-bot/.env
ExecStart=/usr/bin/python3 /opt/telegram-bot/bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable telegram-bot
sudo systemctl start telegram-bot
sudo systemctl status telegram-bot
```

### Docker on VPS

1. Install Docker and Docker Compose on your VPS
2. Clone the repository or upload files
3. Configure `.env` file
4. Run with Docker Compose:
   ```bash
   docker-compose up -d
   ```
5. Monitor with:
   ```bash
   docker-compose logs -f
   ```

### Health Monitoring

The bot exposes a health check endpoint at `http://localhost:8080/health`:

```bash
# Check health
curl http://localhost:8080/health

# Check statistics (last 24 hours)
curl http://localhost:8080/stats
```

Response format:
```json
{
  "status": "healthy",
  "service": "telegram-case-bot"
}
```

Stats response:
```json
{
  "last_24_hours": {
    "rows_inserted": 150,
    "duplicates_detected": 3
  }
}
```

## Troubleshooting

### Bot not responding

1. Check bot token is correct
2. Verify bot has permissions in the group
3. Check logs for errors: `docker-compose logs -f`
4. Test health endpoint: `curl http://localhost:8080/health`

### Google Sheets connection errors

1. Verify service account JSON is valid
2. Check spreadsheet is shared with service account email
3. Verify Sheets API is enabled in Google Cloud Console
4. Check service account has "Editor" permissions on the spreadsheet

### Parsing errors

1. Check field names match expected format (see /help)
2. Verify required fields are present
3. Check date formats are valid
4. View raw error message in bot response

### Duplicate detection not working

1. Verify `RowUUID` column exists in sheet
2. Check UUID cache is loading (see logs)
3. Run `/sync_schema` to verify schema

### Permission denied errors

1. Check file permissions on credentials file
2. Verify service account has correct IAM roles
3. Check Docker volume mounts are correct

## Architecture Decisions

### Design Choices

1. **Environment-based Configuration**: All secrets via environment variables for security and flexibility
2. **Idempotency**: UUID-based deduplication prevents duplicate submissions on retries
3. **Batch Processing**: Supports up to 200 cases per message (configurable)
4. **Timezone Handling**: Stores both UTC and local time for audit trail
5. **Graceful Degradation**: Partial failures reported, valid cases still processed
6. **Audit Trail**: Every submission tracked with user ID, username, message ID, timestamp
7. **Schema Evolution**: Safe schema updates that add columns without removing data

### Technology Choices

- **python-telegram-bot v21**: Modern async API, active development
- **gspread**: Simple, Pythonic Google Sheets interface
- **pytz**: Robust timezone handling
- **Flask**: Lightweight health check server
- **pytest**: Comprehensive testing framework

### Security Considerations

- Service account credentials never logged
- Admin commands restricted by user ID
- Read-only volume mounts in Docker
- No secrets in repository
- Health endpoint provides minimal information
- Failed auth attempts logged

## Contributing

### Running Tests Before Commit

```bash
pytest
```

### Code Style

Follow PEP 8 guidelines. Format code with:
```bash
black *.py tests/*.py
```

### Adding New Case Types

1. Add field mappings to `FIELD_MAPPINGS` in `parser.py`
2. Add required fields to `REQUIRED_FIELDS` in `parser.py`
3. Add column schema to `get_column_schema()` in `parser.py`
4. Add command handler in `bot.py`
5. Add tests in `tests/test_parser.py`
6. Update README with new format

## License

This project is provided as-is for internal use. Modify as needed for your organization.

## Support

For issues and questions:
1. Check the troubleshooting section above
2. Review logs: `docker-compose logs -f` or `journalctl -u telegram-bot -f`
3. Test with `/help` command for format examples
4. Verify configuration with `./scripts/migrate_schema.sh`

## Changelog

### Version 1.0.0 (2025-12-10)
- Initial production release
- Support for three case types (Accessorial, Rejection, Not Our Trailer)
- Multi-case submission with robust parsing
- Automatic deduplication
- Docker support
- Health check endpoint
- Comprehensive test suite
- Complete documentation
