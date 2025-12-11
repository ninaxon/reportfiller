# Deployment & Testing Checklist

Use this checklist to verify your Telegram Case Submission Bot is properly set up and functioning.

## Pre-Deployment Checklist

### 1. Prerequisites ✅

- [ ] Python 3.11+ installed (or Docker)
- [ ] Telegram bot created via @BotFather
- [ ] Bot token saved
- [ ] Admin Telegram user IDs obtained (message @userinfobot)
- [ ] Google Cloud project created
- [ ] Google Sheets API enabled
- [ ] Service account created and JSON key downloaded
- [ ] Google Spreadsheet created
- [ ] Spreadsheet shared with service account email (Editor permission)
- [ ] Spreadsheet ID copied from URL

### 2. Project Setup ✅

- [ ] Project files downloaded/cloned
- [ ] `.env.example` copied to `.env`
- [ ] `.env` file edited with correct values:
  - [ ] `TELEGRAM_BOT_TOKEN` set
  - [ ] `TELEGRAM_ADMIN_IDS` set (comma-separated)
  - [ ] `GOOGLE_SHEETS_SPREADSHEET_ID` set
  - [ ] Service account credentials configured (JSON or FILE)
  - [ ] `LOCAL_TIMEZONE` set (if needed)
- [ ] `credentials/` directory created (if using file)
- [ ] Service account JSON placed in `credentials/`
- [ ] File permissions verified (credentials should be 600)

### 3. Dependencies ✅

- [ ] Docker installed (for Docker deployment)
- [ ] Python dependencies installed: `pip install -r requirements.txt` (for local)
- [ ] Scripts made executable: `chmod +x scripts/*.sh`

## Deployment Checklist

### Docker Deployment

- [ ] `docker-compose.yml` reviewed and customized (if needed)
- [ ] Docker daemon running
- [ ] Build successful: `docker-compose build`
- [ ] Container started: `docker-compose up -d`
- [ ] Container running: `docker ps`
- [ ] Logs accessible: `docker-compose logs -f`
- [ ] No errors in startup logs

### Local Deployment

- [ ] Virtual environment created (recommended): `python -m venv venv`
- [ ] Virtual environment activated: `source venv/bin/activate`
- [ ] Dependencies installed: `pip install -r requirements.txt`
- [ ] Bot started: `./scripts/run.sh` or `python bot.py`
- [ ] No errors in startup output
- [ ] Process running in background or terminal

### Systemd Deployment (Linux Production)

- [ ] Service file copied: `sudo cp examples/telegram-bot.service /etc/systemd/system/`
- [ ] Service file edited with correct paths
- [ ] Daemon reloaded: `sudo systemctl daemon-reload`
- [ ] Service enabled: `sudo systemctl enable telegram-bot`
- [ ] Service started: `sudo systemctl start telegram-bot`
- [ ] Service status verified: `sudo systemctl status telegram-bot`
- [ ] Logs accessible: `sudo journalctl -u telegram-bot -f`

## Health Checks ✅

### System Health

- [ ] Health endpoint responding: `curl http://localhost:8080/health`
  - Expected: `{"status": "healthy", "service": "telegram-case-bot"}`
- [ ] Stats endpoint responding: `curl http://localhost:8080/stats`
  - Expected: JSON with `last_24_hours` data
- [ ] Bot process running (check with `ps aux | grep bot.py` or `docker ps`)
- [ ] No error messages in logs

### Google Sheets Connection

- [ ] Schema migration script runs: `./scripts/migrate_schema.sh`
- [ ] All four sheets created:
  - [ ] `accessorial`
  - [ ] `rejection`
  - [ ] `not_our_trailer`
  - [ ] `duplicates`
- [ ] Header rows present in all sheets
- [ ] No permission errors
- [ ] Script completes successfully

## Functional Testing Checklist

### Basic Telegram Interaction

- [ ] Bot added to a Telegram group
- [ ] Bot has permissions to read messages in group
- [ ] `/start` command works
  - [ ] Bot responds with welcome message
  - [ ] Command list displayed
- [ ] `/help` command works
  - [ ] Detailed help message shown
  - [ ] Format examples included
  - [ ] All case types mentioned

### Accessorial Case Submission

- [ ] Send `/accessorial`
  - [ ] Bot responds with prompt message
- [ ] Paste single valid case:
  ```
  Load number: TEST-ACC-001
  DRIVER: Test Driver
  ACTION: Test Action
  ```
- [ ] Bot responds with success message
- [ ] Check Google Sheets `accessorial` tab:
  - [ ] New row appears
  - [ ] `LoadNumber` = TEST-ACC-001
  - [ ] `Driver` = Test Driver
  - [ ] `Action` = Test Action
  - [ ] `SubmittedByTelegramID` = your user ID
  - [ ] `SubmittedByName` = your username
  - [ ] `ProcessedAtUTC` = recent timestamp
  - [ ] `RowUUID` = generated UUID

### Rejection Case Submission

- [ ] Send `/rejection`
- [ ] Paste valid case:
  ```
  LOAD ID: TEST-REJ-001
  DRIVER: Test Driver
  STATUS: Rejected
  ```
- [ ] Bot responds with success
- [ ] Check `rejection` sheet:
  - [ ] New row appears with correct data
  - [ ] All audit fields populated

### Not Our Trailer Case Submission

- [ ] Send `/not_our_trailer`
- [ ] Paste valid case:
  ```
  Load number: TEST-NOT-001
  Driver: Test Driver
  Trailer number: TRL-TEST-001
  ```
- [ ] Bot responds with success
- [ ] Check `not_our_trailer` sheet:
  - [ ] New row appears with correct data
  - [ ] All audit fields populated

### Multi-Case Submission

- [ ] Send `/accessorial`
- [ ] Paste multiple cases separated by blank line:
  ```
  Load number: MULTI-001
  DRIVER: Driver A
  ACTION: Action A

  Load number: MULTI-002
  DRIVER: Driver B
  ACTION: Action B
  ```
- [ ] Bot responds: "2 case(s) inserted successfully"
- [ ] Check sheet:
  - [ ] Both rows appear
  - [ ] Data correct for both cases

### Multi-Case with Separator

- [ ] Send `/rejection`
- [ ] Paste cases separated by `---`:
  ```
  LOAD ID: SEP-001
  DRIVER: Driver A
  STATUS: Rejected
  ---
  LOAD ID: SEP-002
  DRIVER: Driver B
  STATUS: Rejected
  ```
- [ ] Bot responds: "2 case(s) inserted successfully"
- [ ] Check sheet:
  - [ ] Both rows appear

### Error Handling - Missing Required Field

- [ ] Send `/accessorial`
- [ ] Paste case missing required field:
  ```
  Load number: ERR-001
  ACTION: Missing Driver
  ```
- [ ] Bot responds with error message
  - [ ] Error mentions missing field "driver"
  - [ ] Clear guidance provided
- [ ] Check sheet:
  - [ ] No new row inserted (error case not saved)

### Error Handling - Partial Batch Failure

- [ ] Send `/accessorial`
- [ ] Paste mixed valid/invalid cases:
  ```
  Load number: MIX-001
  DRIVER: Valid
  ACTION: Valid

  Load number: MIX-002
  ACTION: Invalid - missing driver
  ```
- [ ] Bot responds:
  - [ ] "1 case(s) inserted successfully"
  - [ ] "1 case(s) failed validation"
  - [ ] Error details for block #2
- [ ] Check sheet:
  - [ ] Only valid case (MIX-001) inserted

### Duplicate Detection

- [ ] Send `/accessorial` with test case:
  ```
  Load number: DUP-001
  DRIVER: Duplicate Test
  ACTION: Original
  AMOUNT: 100
  Started date: 2025-12-05 10:00
  ```
- [ ] Bot responds: "1 case(s) inserted successfully"
- [ ] Send EXACT SAME case again
- [ ] Bot responds:
  - [ ] "0 case(s) inserted successfully"
  - [ ] "1 duplicate(s) skipped"
- [ ] Check `duplicates` sheet:
  - [ ] Duplicate entry logged
  - [ ] Original row UUID referenced
  - [ ] Timestamp recorded

### Date Format Variations

- [ ] Send `/accessorial`
- [ ] Paste cases with different date formats:
  ```
  Load number: DATE-001
  DRIVER: Test
  ACTION: Test
  Started date: 2025-12-05 09:30

  ---

  Load number: DATE-002
  DRIVER: Test
  ACTION: Test
  Started date: 12/05/2025 09:30 AM

  ---

  Load number: DATE-003
  DRIVER: Test
  ACTION: Test
  Started date: Jan 5 2025 09:30
  ```
- [ ] All 3 cases inserted successfully
- [ ] Check sheet:
  - [ ] Dates normalized correctly
  - [ ] UTC times populated
  - [ ] Local times displayed

### Cancel Workflow

- [ ] Send `/accessorial`
- [ ] Send `cancel` or `/cancel`
- [ ] Bot responds: "Submission cancelled"
- [ ] Send random text
- [ ] Bot does NOT process it as a case
  - [ ] No new rows in sheet

### Admin Commands (Admin User Only)

- [ ] From admin account, send `/sync_schema`
- [ ] Bot responds with schema verification results
  - [ ] Either "No changes needed" or list of changes
  - [ ] No errors
- [ ] From non-admin account, send `/sync_schema`
- [ ] Bot responds: "This command is restricted to administrators"

### Field Variations

- [ ] Test case-insensitive field names:
  ```
  LOAD NUMBER: VAR-001
  driver: Test
  AcTiOn: Test
  ```
- [ ] Test field name variations:
  ```
  Load number: VAR-002
  DRIVER: Test
  ACTION: Test
  ```
- [ ] Test load_id vs Load ID vs LoadID
- [ ] All variations parsed correctly

### Amount Formatting

- [ ] Test various amount formats:
  ```
  Load number: AMT-001
  DRIVER: Test
  ACTION: Test
  AMOUNT: 150.00

  ---

  Load number: AMT-002
  DRIVER: Test
  ACTION: Test
  AMOUNT: $1,250.50

  ---

  Load number: AMT-003
  DRIVER: Test
  ACTION: Test
  AMOUNT: 75
  ```
- [ ] All amounts parsed correctly
- [ ] Check sheet: amounts normalized to decimal format

### Large Batch Test

- [ ] Create message with 50 cases (use examples/)
- [ ] Submit via `/accessorial`
- [ ] Bot processes successfully
  - [ ] All 50 cases reported as inserted
  - [ ] Processing completes within reasonable time (<30s)
- [ ] Check sheet: all 50 rows present

## Production Readiness Checklist

### Security

- [ ] `.env` file NOT committed to version control
- [ ] Credentials files in `.gitignore`
- [ ] Service account JSON has read-only permissions (if using volume mount)
- [ ] Admin user IDs configured correctly
- [ ] No secrets in logs: `docker-compose logs | grep -i "token\|key\|secret"`

### Performance

- [ ] Response time acceptable for single case (<5s)
- [ ] Response time acceptable for 10 cases (<10s)
- [ ] Memory usage normal: `docker stats` (should be <200MB typical)
- [ ] CPU usage normal: `docker stats` (should be <10% typical)
- [ ] No memory leaks after prolonged use

### Monitoring

- [ ] Health endpoint accessible from monitoring system
- [ ] Stats endpoint accessible
- [ ] Logs being collected/rotated properly
- [ ] Log level appropriate (INFO for production)
- [ ] Alerts configured (if using monitoring system)

### Backup & Recovery

- [ ] `.env` file backed up (secure location)
- [ ] Service account JSON backed up (secure location)
- [ ] Google Sheets data backed up (manual download or automated)
- [ ] Recovery procedure documented
- [ ] Tested restoring from backup

### Documentation

- [ ] Team members trained on usage
- [ ] Usage guide shared with supervisors
- [ ] Admin access list documented
- [ ] Troubleshooting guide accessible
- [ ] Contact information for support

## Post-Deployment Tasks

### Day 1

- [ ] Monitor logs for first 24 hours
- [ ] Watch for errors or unusual patterns
- [ ] Verify first real submissions work correctly
- [ ] Check Google Sheets data quality
- [ ] Respond to user questions/issues

### Week 1

- [ ] Review submission volume
- [ ] Check for duplicate patterns
- [ ] Verify all case types being used
- [ ] Monitor performance metrics
- [ ] Collect user feedback

### Month 1

- [ ] Review statistics: `curl http://localhost:8080/stats`
- [ ] Analyze most common errors
- [ ] Optimize if needed based on usage patterns
- [ ] Update documentation based on FAQs
- [ ] Consider feature enhancements

## Troubleshooting Checklist

If something isn't working, check:

- [ ] Logs: `docker-compose logs -f` or `journalctl -u telegram-bot -f`
- [ ] Environment variables: `docker-compose config` or `cat .env`
- [ ] Bot token validity: Test with `curl https://api.telegram.org/bot<TOKEN>/getMe`
- [ ] Network connectivity: Can bot reach Telegram API?
- [ ] Google Sheets API: Can bot reach Google APIs?
- [ ] Service account permissions: Shared with Editor access?
- [ ] Disk space: `df -h`
- [ ] Memory availability: `free -h`
- [ ] Process status: `ps aux | grep bot.py` or `docker ps`

## Rollback Plan

If deployment fails:

- [ ] Stop bot: `docker-compose down` or `sudo systemctl stop telegram-bot`
- [ ] Review logs to identify issue
- [ ] Fix configuration
- [ ] Test with: `python bot.py` (local test)
- [ ] Redeploy when issue resolved

## Success Criteria

Your deployment is successful when:

- ✅ Health endpoint returns healthy status
- ✅ All four sheets created with correct headers
- ✅ Test submission of each case type works
- ✅ Multi-case submission works
- ✅ Duplicate detection works
- ✅ Error messages are clear and helpful
- ✅ Audit fields populated correctly
- ✅ No errors in logs during normal operation
- ✅ Response times acceptable
- ✅ Users can successfully submit cases

## Resources

- **Setup Help**: [QUICKSTART.md](QUICKSTART.md)
- **Complete Docs**: [README.md](README.md)
- **Testing Guide**: [TESTING.md](TESTING.md)
- **Architecture**: [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)
- **Delivery Info**: [DELIVERY.md](DELIVERY.md)
- **Test Examples**: [examples/](examples/)

---

**Check all boxes before marking deployment as complete!**

Print this checklist and work through it systematically.
Mark each item as you verify it.

Good luck! 🚀
