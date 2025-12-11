# Testing Guide

Comprehensive testing documentation for the Telegram Case Submission Bot.

## Test Suite Overview

The project includes:
- **60+ unit tests** for parser logic
- **10+ unit tests** for sheets manager
- **Integration test scenarios** for end-to-end validation
- **Example test cases** for all three case types

## Running Tests

### Quick Test

```bash
# Run all tests
pytest

# Expected output:
# tests/test_parser.py ...................... [ 60%]
# tests/test_sheets_manager.py .......... [100%]
# ===================== 70 passed in 2.5s ======================
```

### Verbose Testing

```bash
# Run with detailed output
pytest -v

# Run specific test file
pytest tests/test_parser.py -v

# Run specific test class
pytest tests/test_parser.py::TestParseCaseBlock -v

# Run specific test
pytest tests/test_parser.py::TestParseCaseBlock::test_accessorial_valid -v
```

### Coverage Testing

```bash
# Install coverage tool
pip install pytest-cov

# Run with coverage report
pytest --cov=. --cov-report=html --cov-report=term

# View HTML report
open htmlcov/index.html
```

### Test Markers

```bash
# Run only unit tests
pytest -m unit

# Run only integration tests
pytest -m integration

# Skip slow tests
pytest -m "not slow"
```

## Unit Tests

### Parser Tests (test_parser.py)

**Message Splitting:**
- Single block parsing
- Multiple blocks with blank lines
- Multiple blocks with `---` separator
- Mixed separators
- Empty messages
- Whitespace handling

**Field Normalization:**
- Exact field name matching
- Case-insensitive matching
- Field names with colons
- Extra spaces in field names
- Field name variations
- Unknown field handling

**Date/Time Parsing:**
- ISO format (2025-12-05T09:30:00)
- US format (12/05/2025 09:30 AM)
- Simple dates (2025-12-05)
- Natural language (Jan 2 2025)
- Invalid dates
- Empty strings

**Field Value Parsing:**
- Decimal amounts
- Currency symbols ($150.00)
- Comma separators (1,150.50)
- Boolean fields (yes/no)
- Date fields
- String fields
- Empty values

**Case Block Parsing:**
- Valid accessorial cases
- Valid rejection cases
- Valid not-our-trailer cases
- Missing required fields
- Extra unknown fields
- Case-insensitive keys
- Field order independence

**Multi-Case Parsing:**
- Single case success
- Multiple cases success
- Mixed success and failure
- Max cases limit
- Block number tracking

**Datetime Handling:**
- Naive datetime to UTC conversion
- Aware datetime conversion
- Timezone display formatting
- None value handling

**Real-World Examples:**
- Specification examples
- Complex multi-field cases
- Edge cases

### Sheets Manager Tests (test_sheets_manager.py)

**UUID Computation:**
- Stable UUID generation
- Different cases produce different UUIDs
- UUID format validation

**Row Data Preparation:**
- Field mapping
- Datetime formatting
- Audit field inclusion

**Duplicate Detection:**
- No duplicate scenarios
- Duplicate found scenarios
- Cache loading

**Case Insertion:**
- Single case insertion
- Multiple cases insertion
- Duplicate handling
- Batch operations

**Schema Verification:**
- All columns present
- Missing columns detection
- Column addition

## Integration Testing

### Manual Integration Test Script

Create a test checklist and execute each scenario:

#### Test 1: Basic Functionality

```bash
# Start bot
docker-compose up -d

# Test health endpoint
curl http://localhost:8080/health
# Expected: {"status": "healthy", "service": "telegram-case-bot"}
```

In Telegram:
1. Send `/start`
   - Expected: Welcome message with command list
2. Send `/help`
   - Expected: Detailed help with examples

#### Test 2: Single Case Submission

Send `/accessorial` then:
```
Load number: TEST-001
DRIVER: Test Driver
ACTION: Test Action
AMOUNT: 100.00
```

Expected response:
```
✅ Accessorial Submission Complete
✓ 1 case(s) inserted successfully
[View Spreadsheet](...)
```

Verify in Google Sheets:
- New row appears in `accessorial` sheet
- All fields populated correctly
- Audit fields (SubmittedByTelegramID, etc.) present

#### Test 3: Multiple Cases Submission

Send `/rejection` then:
```
LOAD ID: TEST-002
DRIVER: Driver A
STATUS: Rejected

---

LOAD ID: TEST-003
DRIVER: Driver B
STATUS: Rejected
```

Expected response:
```
✅ Rejection Submission Complete
✓ 2 case(s) inserted successfully
```

#### Test 4: Missing Required Field

Send `/not_our_trailer` then:
```
Load number: TEST-004
Trailer number: TRL-001
```

Expected response:
```
✅ Not Our Trailer Submission Complete
✗ 1 case(s) failed validation

Failed Cases:
• Block #1: Missing required fields: driver
```

#### Test 5: Duplicate Detection

Submit same case twice:

First submission:
```
/accessorial
Load number: DUP-TEST
DRIVER: Duplicate Test
ACTION: Test
AMOUNT: 100
```

Second submission (same data):
```
/accessorial
Load number: DUP-TEST
DRIVER: Duplicate Test
ACTION: Test
AMOUNT: 100
```

Expected first response:
```
✓ 1 case(s) inserted successfully
```

Expected second response:
```
⊗ 1 duplicate(s) skipped
```

Verify in `duplicates` sheet:
- Duplicate entry logged
- Original row UUID referenced

#### Test 6: Date Format Variations

Send `/accessorial` then:
```
Load number: DATE-001
DRIVER: Date Test 1
ACTION: Test
Started date: 2025-12-05 09:30

---

Load number: DATE-002
DRIVER: Date Test 2
ACTION: Test
Started date: 12/05/2025 09:30 AM

---

Load number: DATE-003
DRIVER: Date Test 3
ACTION: Test
Started date: Jan 5 2025 09:30
```

Expected: All 3 cases inserted successfully
Verify: Dates normalized to UTC in sheet

#### Test 7: Large Batch

Create a message with 50 cases and submit.

Expected:
- All 50 cases inserted successfully
- Processing completes within 10 seconds
- No timeouts or errors

#### Test 8: Schema Sync (Admin Only)

From admin account, send `/sync_schema`

Expected response:
```
✅ Schema verification complete.
All schemas are up to date. No changes needed.
```

Or if columns missing:
```
✅ Schema verification complete.

Changes made:
accessorial:
  • Added column: NewColumn
```

#### Test 9: Cancel Command

Send `/accessorial` then send `/cancel`

Expected response:
```
❌ Submission cancelled.
```

Next message should not be processed as a case.

#### Test 10: Non-Admin Schema Sync

From non-admin account, send `/sync_schema`

Expected response:
```
❌ This command is restricted to administrators.
```

### Example Test Cases

Use the provided example files for comprehensive testing:

```bash
# Test with accessorial examples
cat examples/accessorial_examples.txt

# Test with rejection examples
cat examples/rejection_examples.txt

# Test with not-our-trailer examples
cat examples/not_our_trailer_examples.txt
```

Each example file contains:
- Valid single cases
- Valid multiple cases
- Various date formats
- Field variations
- Error cases
- Edge cases
- Real-world scenarios

## Performance Testing

### Load Testing

Test bot performance under load:

```python
# Create load_test.py
import asyncio
from telegram import Bot

async def send_test_cases(bot_token, chat_id, count):
    bot = Bot(bot_token)

    for i in range(count):
        message = f"""
Load number: LOAD-{i:05d}
DRIVER: Load Test Driver {i}
ACTION: Load Test Action
"""
        await bot.send_message(chat_id, "/accessorial")
        await asyncio.sleep(0.5)
        await bot.send_message(chat_id, message)
        await asyncio.sleep(1)

# Run: python load_test.py
```

Monitor:
- Response times
- Memory usage: `docker stats`
- Error rates in logs
- Google Sheets API quota

### Stress Testing

Test maximum cases per message:

```bash
# Generate 200 cases
python -c "
for i in range(200):
    print(f'Load number: STRESS-{i:03d}')
    print(f'DRIVER: Stress Test {i}')
    print('ACTION: Stress Test')
    print('---')
" > /tmp/stress_test.txt
```

Send via Telegram and verify:
- All 200 cases inserted
- No timeout errors
- Acceptable processing time (<30s)

## Continuous Integration

### GitHub Actions Example

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v2

    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.11'

    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-cov

    - name: Run tests
      run: pytest --cov=. --cov-report=xml

    - name: Upload coverage
      uses: codecov/codecov-action@v2
```

## Test Data Cleanup

After testing, clean up test data:

```python
# cleanup_test_data.py
from sheets_manager import SheetsManager
from config import Config

manager = SheetsManager(
    Config.GOOGLE_SHEETS_SPREADSHEET_ID,
    Config.get_service_account_info(),
    Config.LOCAL_TIMEZONE
)
manager.connect()

# Remove rows where LoadNumber starts with "TEST-"
# Or manually delete test rows from spreadsheet
```

## Debugging Failed Tests

### View Detailed Error Output

```bash
# Run with full traceback
pytest --tb=long

# Run with print statements shown
pytest -s

# Run with pdb debugger on failure
pytest --pdb
```

### Common Test Failures

**ImportError:**
```bash
# Install missing dependencies
pip install -r requirements.txt
```

**Mock object errors:**
```bash
# Check mock setup in tests
# Ensure gspread is mocked properly
```

**Assertion errors:**
```bash
# Review expected vs actual values
# Check if parser logic changed
```

## Test Maintenance

### Adding New Tests

When adding a new feature:

1. Write test first (TDD approach)
2. Implement feature
3. Verify test passes
4. Add integration test scenario

Example:
```python
# In test_parser.py
def test_new_field_parsing(self):
    """Test parsing new field type."""
    result = parse_field_value("new_field", "value", CaseType.ACCESSORIAL)
    assert result == "expected_value"
```

### Updating Tests

When modifying parser:

1. Update relevant unit tests
2. Update integration test scenarios
3. Update example files if needed
4. Run full test suite: `pytest`

## Test Coverage Goals

Target coverage:
- **Parser module:** >90% coverage
- **Sheets manager:** >80% coverage
- **Config module:** >70% coverage
- **Bot module:** >60% coverage (harder to test async Telegram code)

Check current coverage:
```bash
pytest --cov=. --cov-report=term-missing
```

## Reporting Issues

When reporting test failures:

1. Include pytest output: `pytest -v > test_output.txt`
2. Include Python version: `python --version`
3. Include dependency versions: `pip freeze`
4. Describe expected vs actual behavior
5. Provide minimal reproduction steps

## Summary

- Run `pytest` before committing changes
- Use provided example files for manual testing
- Test all three case types
- Verify duplicate detection
- Test error scenarios
- Monitor performance under load
- Keep tests updated with code changes

For more help: See [README.md](README.md) or [QUICKSTART.md](QUICKSTART.md)
