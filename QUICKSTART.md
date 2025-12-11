# Quick Start Guide

Get the Telegram Case Submission Bot running in 5 minutes.

## Prerequisites

- Python 3.11+ or Docker
- Telegram bot token
- Google service account JSON
- Google Spreadsheet ID

## Quick Setup

### 1. Clone and Configure

```bash
# Navigate to project directory
cd reportfiller

# Copy environment template
cp .env.example .env

# Edit .env with your credentials
nano .env
```

Required environment variables:
```env
TELEGRAM_BOT_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
TELEGRAM_ADMIN_IDS=123456789
GOOGLE_SHEETS_SPREADSHEET_ID=1a2b3c4d5e6f7g8h9i0j
GOOGLE_SERVICE_ACCOUNT_FILE=./credentials/service-account.json
```

### 2. Add Service Account Credentials

```bash
# Create credentials directory
mkdir -p credentials

# Copy your service account JSON file
cp ~/Downloads/service-account.json credentials/

# Make sure it's readable
chmod 600 credentials/service-account.json
```

### 3. Share Spreadsheet

1. Open your Google Spreadsheet
2. Click "Share" button
3. Add the service account email (from the JSON file: `client_email`)
4. Give "Editor" permissions
5. Click "Done"

### 4. Run with Docker (Recommended)

```bash
# Start the bot
docker-compose up -d

# View logs
docker-compose logs -f

# Check status
curl http://localhost:8080/health
```

### 5. Or Run Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Run the bot
./scripts/run.sh
```

## First Test

1. Add your bot to a Telegram group
2. Send `/start` to see available commands
3. Send `/help` to see format examples
4. Try submitting a test case:

```
/accessorial
Load number: TEST-001
DRIVER: Test Driver
ACTION: Test Action
```

5. Check your Google Spreadsheet for the new row!

## Verify Setup

```bash
# Test Google Sheets connection and create/verify schemas
./scripts/migrate_schema.sh
```

You should see:
```
✓ Connected to spreadsheet: Your Spreadsheet Name
✓ Verifying Accessorial sheet...
✓ Schema is up to date
...
```

## Common Issues

**Bot not responding?**
- Check bot token: `echo $TELEGRAM_BOT_TOKEN`
- Check logs: `docker-compose logs -f`

**Google Sheets error?**
- Verify spreadsheet is shared with service account
- Check Google Sheets API is enabled
- Test with: `./scripts/migrate_schema.sh`

**Permission denied?**
- Check file permissions: `ls -l credentials/`
- Make scripts executable: `chmod +x scripts/*.sh`

## Next Steps

- Read [README.md](README.md) for complete documentation
- Review [examples/](examples/) for test cases
- Configure admin IDs for `/sync_schema` command
- Set up monitoring with health endpoint
- Deploy to production with systemd or Docker

## Quick Commands Reference

```bash
# Local development
./scripts/run.sh

# Docker
docker-compose up -d           # Start
docker-compose logs -f         # View logs
docker-compose restart         # Restart
docker-compose down            # Stop

# Testing
pytest                         # Run tests
./scripts/migrate_schema.sh    # Verify schemas

# Monitoring
curl http://localhost:8080/health    # Health check
curl http://localhost:8080/stats     # Statistics
```

## Support

See [README.md](README.md) for detailed documentation and troubleshooting.
