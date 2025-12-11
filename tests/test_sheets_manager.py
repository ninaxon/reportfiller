"""
Unit tests for sheets_manager module.
"""
import pytest
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime
import pytz

from sheets_manager import SheetsManager
from parser import CaseType


@pytest.fixture
def mock_service_account_info():
    """Mock service account credentials."""
    return {
        "type": "service_account",
        "project_id": "test-project",
        "private_key_id": "key-id",
        "private_key": "fake-key",
        "client_email": "test@test.iam.gserviceaccount.com",
        "client_id": "123456",
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
    }


@pytest.fixture
def mock_sheets_manager(mock_service_account_info):
    """Create a sheets manager with mocked gspread client."""
    with patch('sheets_manager.gspread.authorize') as mock_authorize:
        mock_client = MagicMock()
        mock_spreadsheet = MagicMock()
        mock_client.open_by_key.return_value = mock_spreadsheet

        mock_authorize.return_value = mock_client

        manager = SheetsManager(
            spreadsheet_id="test-sheet-id",
            service_account_info=mock_service_account_info,
            local_tz="America/Chicago"
        )
        manager.client = mock_client
        manager.spreadsheet = mock_spreadsheet

        return manager


class TestComputeRowUUID:
    """Test row UUID computation for deduplication."""

    def test_accessorial_uuid_stable(self, mock_sheets_manager):
        """Test that UUID is stable for same accessorial case."""
        case1 = {
            "load_number": "12345",
            "driver": "John Doe",
            "action": "Pickup delay",
            "amount": 150.0,
        }
        case2 = {
            "load_number": "12345",
            "driver": "John Doe",
            "action": "Pickup delay",
            "amount": 150.0,
        }

        uuid1 = mock_sheets_manager.compute_row_uuid(case1, CaseType.ACCESSORIAL)
        uuid2 = mock_sheets_manager.compute_row_uuid(case2, CaseType.ACCESSORIAL)

        assert uuid1 == uuid2

    def test_accessorial_uuid_different(self, mock_sheets_manager):
        """Test that UUID differs for different cases."""
        case1 = {
            "load_number": "12345",
            "driver": "John Doe",
            "action": "Pickup delay",
            "amount": 150.0,
        }
        case2 = {
            "load_number": "12346",  # Different load number
            "driver": "John Doe",
            "action": "Pickup delay",
            "amount": 150.0,
        }

        uuid1 = mock_sheets_manager.compute_row_uuid(case1, CaseType.ACCESSORIAL)
        uuid2 = mock_sheets_manager.compute_row_uuid(case2, CaseType.ACCESSORIAL)

        assert uuid1 != uuid2

    def test_rejection_uuid(self, mock_sheets_manager):
        """Test UUID computation for rejection case."""
        case = {
            "load_id": "98765",
            "driver": "Jane Smith",
            "status": "Rejected",
        }

        uuid = mock_sheets_manager.compute_row_uuid(case, CaseType.REJECTION)
        assert uuid.startswith("rej-")
        assert len(uuid) > 10

    def test_not_our_trailer_uuid(self, mock_sheets_manager):
        """Test UUID computation for not-our-trailer case."""
        case = {
            "load_number": "11111",
            "trailer_number": "TRL-999",
            "driver": "Bob Johnson",
        }

        uuid = mock_sheets_manager.compute_row_uuid(case, CaseType.NOT_OUR_TRAILER)
        assert uuid.startswith("not-")


class TestPrepareRowData:
    """Test row data preparation."""

    def test_prepare_accessorial_row(self, mock_sheets_manager):
        """Test preparing an accessorial row."""
        case = {
            "team": "QC-West",
            "load_number": "12345",
            "driver": "John Doe",
            "action": "Pickup delay",
            "amount": 150.0,
            "_raw_text": "TEAM: QC-West\nLoad number: 12345",
        }

        row = mock_sheets_manager.prepare_row_data(
            case,
            CaseType.ACCESSORIAL,
            telegram_user_id=123456,
            telegram_username="testuser",
            telegram_chat_id=-100123456,
            telegram_message_id=789,
        )

        # Row should be a list matching the schema
        assert isinstance(row, list)
        assert len(row) > 0

        # Should contain the UUID (first column)
        assert row[0].startswith("acc-")

        # Should contain audit fields
        assert 123456 in row  # Telegram user ID
        assert "testuser" in row  # Username

    def test_prepare_row_with_datetime(self, mock_sheets_manager):
        """Test preparing row with datetime fields."""
        case = {
            "load_number": "12345",
            "driver": "John Doe",
            "action": "Pickup delay",
            "started_date": datetime(2025, 12, 5, 15, 30),
            "_raw_text": "test",
        }

        row = mock_sheets_manager.prepare_row_data(
            case,
            CaseType.ACCESSORIAL,
            telegram_user_id=123456,
            telegram_username="testuser",
            telegram_chat_id=-100123456,
            telegram_message_id=789,
        )

        # Check that date was formatted
        date_strings = [str(item) for item in row if isinstance(item, str) and "2025-12-05" in item]
        assert len(date_strings) > 0


class TestCheckDuplicate:
    """Test duplicate detection."""

    def test_no_duplicate(self, mock_sheets_manager):
        """Test when row is not a duplicate."""
        mock_worksheet = MagicMock()
        mock_worksheet.get_all_values.return_value = [
            ["RowUUID", "LoadNumber", "Driver"],
            ["acc-abc123", "12345", "John"],
        ]

        mock_sheets_manager.spreadsheet.worksheet.return_value = mock_worksheet
        mock_sheets_manager._load_uuid_cache(CaseType.ACCESSORIAL)

        result = mock_sheets_manager.check_duplicate("acc-xyz789", CaseType.ACCESSORIAL)
        assert result is None

    def test_duplicate_found(self, mock_sheets_manager):
        """Test when row is a duplicate."""
        mock_worksheet = MagicMock()
        mock_worksheet.get_all_values.return_value = [
            ["RowUUID", "LoadNumber", "Driver"],
            ["acc-abc123", "12345", "John"],
        ]

        mock_sheets_manager.spreadsheet.worksheet.return_value = mock_worksheet
        mock_sheets_manager._load_uuid_cache(CaseType.ACCESSORIAL)

        result = mock_sheets_manager.check_duplicate("acc-abc123", CaseType.ACCESSORIAL)
        assert result == 2  # Row number


class TestInsertCases:
    """Test case insertion with deduplication."""

    def test_insert_single_case(self, mock_sheets_manager):
        """Test inserting a single case."""
        mock_worksheet = MagicMock()
        mock_worksheet.get_all_values.return_value = [
            ["RowUUID", "LoadNumber", "Driver"],
        ]

        mock_sheets_manager.spreadsheet.worksheet.return_value = mock_worksheet

        cases = [{
            "load_number": "12345",
            "driver": "John Doe",
            "action": "Pickup delay",
            "_raw_text": "test",
        }]

        inserted, duplicates = mock_sheets_manager.insert_cases(
            cases,
            CaseType.ACCESSORIAL,
            telegram_user_id=123456,
            telegram_username="testuser",
            telegram_chat_id=-100123456,
            telegram_message_id=789,
        )

        assert len(inserted) == 1
        assert len(duplicates) == 0
        mock_worksheet.append_rows.assert_called_once()

    def test_insert_with_duplicate(self, mock_sheets_manager):
        """Test inserting with a duplicate case."""
        # First load the cache with an existing case
        uuid_for_case = mock_sheets_manager.compute_row_uuid(
            {
                "load_number": "12345",
                "driver": "John Doe",
                "action": "Pickup delay",
            },
            CaseType.ACCESSORIAL
        )

        mock_worksheet = MagicMock()
        mock_worksheet.get_all_values.return_value = [
            ["RowUUID", "LoadNumber", "Driver"],
            [uuid_for_case, "12345", "John Doe"],
        ]

        mock_sheets_manager.spreadsheet.worksheet.return_value = mock_worksheet
        mock_sheets_manager._load_uuid_cache(CaseType.ACCESSORIAL)

        # Try to insert the same case again
        cases = [{
            "load_number": "12345",
            "driver": "John Doe",
            "action": "Pickup delay",
            "_raw_text": "test",
        }]

        inserted, duplicates = mock_sheets_manager.insert_cases(
            cases,
            CaseType.ACCESSORIAL,
            telegram_user_id=123456,
            telegram_username="testuser",
            telegram_chat_id=-100123456,
            telegram_message_id=789,
        )

        assert len(inserted) == 0
        assert len(duplicates) == 1

    def test_insert_multiple_cases(self, mock_sheets_manager):
        """Test inserting multiple cases."""
        mock_worksheet = MagicMock()
        mock_worksheet.get_all_values.return_value = [
            ["RowUUID", "LoadNumber", "Driver"],
        ]

        mock_sheets_manager.spreadsheet.worksheet.return_value = mock_worksheet

        cases = [
            {
                "load_number": "12345",
                "driver": "John Doe",
                "action": "Pickup delay",
                "_raw_text": "test1",
            },
            {
                "load_number": "12346",
                "driver": "Jane Roe",
                "action": "Fuel stop",
                "_raw_text": "test2",
            },
        ]

        inserted, duplicates = mock_sheets_manager.insert_cases(
            cases,
            CaseType.ACCESSORIAL,
            telegram_user_id=123456,
            telegram_username="testuser",
            telegram_chat_id=-100123456,
            telegram_message_id=789,
        )

        assert len(inserted) == 2
        assert len(duplicates) == 0
        # Should insert 2 rows
        call_args = mock_worksheet.append_rows.call_args
        assert len(call_args[0][0]) == 2


class TestSchemaVerification:
    """Test schema verification and updates."""

    def test_verify_schema_all_present(self, mock_sheets_manager):
        """Test schema verification when all columns are present."""
        from parser import get_column_schema

        schema = get_column_schema(CaseType.ACCESSORIAL)

        mock_worksheet = MagicMock()
        mock_worksheet.row_values.return_value = schema

        mock_sheets_manager.spreadsheet.worksheet.return_value = mock_worksheet

        success, changes = mock_sheets_manager.verify_and_update_schema(
            CaseType.ACCESSORIAL,
            schema
        )

        assert success is True
        assert len(changes) == 0

    def test_verify_schema_missing_columns(self, mock_sheets_manager):
        """Test schema verification with missing columns."""
        from parser import get_column_schema

        schema = get_column_schema(CaseType.ACCESSORIAL)
        partial_schema = schema[:5]  # Only first 5 columns

        mock_worksheet = MagicMock()
        mock_worksheet.row_values.return_value = partial_schema

        mock_sheets_manager.spreadsheet.worksheet.return_value = mock_worksheet

        success, changes = mock_sheets_manager.verify_and_update_schema(
            CaseType.ACCESSORIAL,
            schema
        )

        assert success is True
        assert len(changes) > 0
        # Should have added missing columns
        assert any("Added column" in change for change in changes)
