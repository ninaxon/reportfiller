"""
Comprehensive unit tests for the parser module.
"""
import pytest
from datetime import datetime
import pytz

from parser import (
    split_message_into_blocks,
    normalize_field_name,
    parse_field_value,
    parse_datetime,
    parse_case_block,
    parse_message,
    ParseError,
    CaseType,
    get_column_schema,
    normalize_datetime_to_utc,
    format_datetime_for_display,
)


class TestSplitMessageIntoBlocks:
    """Test message splitting into case blocks."""

    def test_single_block(self):
        """Test parsing a single case block."""
        text = "TEAM: QC-West\nLoad number: 12345\nDRIVER: John"
        blocks = split_message_into_blocks(text)
        assert len(blocks) == 1
        assert "TEAM: QC-West" in blocks[0]

    def test_multiple_blocks_blank_line(self):
        """Test multiple blocks separated by blank lines."""
        text = "TEAM: QC-West\nLoad number: 12345\n\nTEAM: QC-East\nLoad number: 12346"
        blocks = split_message_into_blocks(text)
        assert len(blocks) == 2
        assert "QC-West" in blocks[0]
        assert "QC-East" in blocks[1]

    def test_multiple_blocks_separator(self):
        """Test multiple blocks separated by ---."""
        text = "TEAM: QC-West\nLoad number: 12345\n---\nTEAM: QC-East\nLoad number: 12346"
        blocks = split_message_into_blocks(text)
        assert len(blocks) == 2

    def test_multiple_blank_lines(self):
        """Test blocks separated by multiple blank lines."""
        text = "TEAM: QC-West\n\n\n\nTEAM: QC-East"
        blocks = split_message_into_blocks(text)
        assert len(blocks) == 2

    def test_mixed_separators(self):
        """Test blocks with mixed separator styles."""
        text = "TEAM: A\n\n---\n\nTEAM: B\n---\nTEAM: C"
        blocks = split_message_into_blocks(text)
        assert len(blocks) == 3

    def test_empty_message(self):
        """Test empty message."""
        blocks = split_message_into_blocks("")
        assert len(blocks) == 0

    def test_whitespace_only(self):
        """Test message with only whitespace."""
        blocks = split_message_into_blocks("   \n\n   \n")
        assert len(blocks) == 0


class TestNormalizeFieldName:
    """Test field name normalization."""

    def test_exact_match(self):
        """Test exact field name match."""
        result = normalize_field_name("team", CaseType.ACCESSORIAL)
        assert result == "team"

    def test_case_insensitive(self):
        """Test case-insensitive matching."""
        result = normalize_field_name("TEAM", CaseType.ACCESSORIAL)
        assert result == "team"

    def test_with_colon(self):
        """Test field name with trailing colon."""
        result = normalize_field_name("TEAM:", CaseType.ACCESSORIAL)
        assert result == "team"

    def test_extra_spaces(self):
        """Test field name with extra spaces."""
        result = normalize_field_name("Load number  :", CaseType.ACCESSORIAL)
        assert result == "load_number"

    def test_load_id_variations(self):
        """Test various Load ID field name variations."""
        for variant in ["Load number", "LOAD ID", "load_id", "LoadNumber"]:
            result = normalize_field_name(variant, CaseType.ACCESSORIAL)
            assert result == "load_number"

    def test_unknown_field(self):
        """Test unknown field name."""
        result = normalize_field_name("UnknownField", CaseType.ACCESSORIAL)
        assert result is None


class TestParseDateTime:
    """Test datetime parsing."""

    def test_iso_format(self):
        """Test ISO format datetime."""
        result = parse_datetime("2025-12-05T09:30:00")
        assert result is not None
        assert result.year == 2025
        assert result.month == 12
        assert result.day == 5

    def test_us_format(self):
        """Test US format datetime."""
        result = parse_datetime("12/05/2025 09:30 AM")
        assert result is not None
        assert result.month == 12
        assert result.day == 5

    def test_simple_date(self):
        """Test simple date without time."""
        result = parse_datetime("2025-12-05")
        assert result is not None
        assert result.year == 2025

    def test_natural_language(self):
        """Test natural language date."""
        result = parse_datetime("Jan 2 2025 15:04")
        assert result is not None
        assert result.month == 1
        assert result.day == 2

    def test_invalid_date(self):
        """Test invalid date string."""
        result = parse_datetime("not a date")
        assert result is None

    def test_empty_string(self):
        """Test empty string."""
        result = parse_datetime("")
        assert result is None


class TestParseFieldValue:
    """Test field value parsing."""

    def test_amount_decimal(self):
        """Test parsing amount as decimal."""
        result = parse_field_value("amount", "150.00", CaseType.ACCESSORIAL)
        assert result == 150.0

    def test_amount_with_currency(self):
        """Test parsing amount with currency symbol."""
        result = parse_field_value("amount", "$150.00", CaseType.ACCESSORIAL)
        assert result == 150.0

    def test_amount_with_commas(self):
        """Test parsing amount with commas."""
        result = parse_field_value("amount", "1,150.50", CaseType.ACCESSORIAL)
        assert result == 1150.5

    def test_amount_invalid(self):
        """Test invalid amount."""
        with pytest.raises(ParseError):
            parse_field_value("amount", "not a number", CaseType.ACCESSORIAL)

    def test_xtra_pay_yes(self):
        """Test parsing xtra_pay field - yes."""
        result = parse_field_value("xtra_pay", "yes", CaseType.ACCESSORIAL)
        assert result == "Yes"

    def test_xtra_pay_no(self):
        """Test parsing xtra_pay field - no."""
        result = parse_field_value("xtra_pay", "no", CaseType.ACCESSORIAL)
        assert result == "No"

    def test_date_field(self):
        """Test parsing date field."""
        result = parse_field_value("started_date", "2025-12-05 09:30", CaseType.ACCESSORIAL)
        assert isinstance(result, datetime)

    def test_string_field(self):
        """Test parsing regular string field."""
        result = parse_field_value("driver", "John Doe", CaseType.ACCESSORIAL)
        assert result == "John Doe"

    def test_empty_value(self):
        """Test parsing empty value."""
        result = parse_field_value("notes", "", CaseType.ACCESSORIAL)
        assert result is None


class TestParseCaseBlock:
    """Test parsing complete case blocks."""

    def test_accessorial_valid(self):
        """Test parsing valid accessorial case."""
        block = """
TEAM: QC-West
BRANCH: Dallas
Load number: 12345
DRIVER: John Doe
ACTION: Pickup delay
AMOUNT: 150.00
Started date: 2025-12-05 09:30
        """
        result = parse_case_block(block.strip(), CaseType.ACCESSORIAL)
        assert result["team"] == "QC-West"
        assert result["load_number"] == "12345"
        assert result["driver"] == "John Doe"
        assert result["action"] == "Pickup delay"
        assert result["amount"] == 150.0

    def test_rejection_valid(self):
        """Test parsing valid rejection case."""
        block = """
OPS: Ops Team
DSP: SuperDSP
Load ID: 98765
DRIVER: Jane Smith
STATUS: Rejected
REASON: Late pickup
        """
        result = parse_case_block(block.strip(), CaseType.REJECTION)
        assert result["ops"] == "Ops Team"
        assert result["load_id"] == "98765"
        assert result["driver"] == "Jane Smith"
        assert result["status"] == "Rejected"

    def test_not_our_trailer_valid(self):
        """Test parsing valid not-our-trailer case."""
        block = """
Team: QC-West
Load number: 11111
DRIVER: Bob Johnson
Trailer number: TRL-999
Status: Dropped
        """
        result = parse_case_block(block.strip(), CaseType.NOT_OUR_TRAILER)
        assert result["team"] == "QC-West"
        assert result["load_number"] == "11111"
        assert result["driver"] == "Bob Johnson"
        assert result["trailer_number"] == "TRL-999"

    def test_missing_required_field(self):
        """Test parsing with missing required field."""
        block = """
TEAM: QC-West
BRANCH: Dallas
ACTION: Pickup delay
        """
        with pytest.raises(ParseError) as exc_info:
            parse_case_block(block.strip(), CaseType.ACCESSORIAL)
        assert "Missing required fields" in str(exc_info.value)

    def test_extra_fields(self):
        """Test parsing with extra unknown fields."""
        block = """
Load number: 12345
DRIVER: John Doe
ACTION: Pickup delay
UNKNOWN_FIELD: Some value
        """
        # Should not fail, just ignore unknown fields
        result = parse_case_block(block.strip(), CaseType.ACCESSORIAL)
        assert result["load_number"] == "12345"

    def test_case_insensitive_keys(self):
        """Test case-insensitive field names."""
        block = """
load NUMBER: 12345
driver: John Doe
AcTiOn: Pickup delay
        """
        result = parse_case_block(block.strip(), CaseType.ACCESSORIAL)
        assert result["load_number"] == "12345"
        assert result["driver"] == "John Doe"

    def test_field_order_independence(self):
        """Test that field order doesn't matter."""
        block = """
ACTION: Pickup delay
DRIVER: John Doe
Load number: 12345
        """
        result = parse_case_block(block.strip(), CaseType.ACCESSORIAL)
        assert result["load_number"] == "12345"
        assert result["driver"] == "John Doe"
        assert result["action"] == "Pickup delay"


class TestParseMessage:
    """Test parsing complete messages with multiple cases."""

    def test_single_case_success(self):
        """Test parsing single successful case."""
        text = """
Load number: 12345
DRIVER: John Doe
ACTION: Pickup delay
        """
        successful, failed = parse_message(text, CaseType.ACCESSORIAL)
        assert len(successful) == 1
        assert len(failed) == 0
        assert successful[0]["load_number"] == "12345"

    def test_multiple_cases_success(self):
        """Test parsing multiple successful cases."""
        text = """
Load number: 12345
DRIVER: John Doe
ACTION: Pickup delay

---

Load number: 12346
DRIVER: Jane Roe
ACTION: Fuel stop
        """
        successful, failed = parse_message(text, CaseType.ACCESSORIAL)
        assert len(successful) == 2
        assert len(failed) == 0
        assert successful[0]["load_number"] == "12345"
        assert successful[1]["load_number"] == "12346"

    def test_mixed_success_and_failure(self):
        """Test parsing with both valid and invalid cases."""
        text = """
Load number: 12345
DRIVER: John Doe
ACTION: Pickup delay

---

Load number: 12346
ACTION: Fuel stop
        """
        successful, failed = parse_message(text, CaseType.ACCESSORIAL)
        assert len(successful) == 1
        assert len(failed) == 1
        assert failed[0][0] == 2  # Block number
        assert "Missing required fields" in failed[0][1]  # Error message

    def test_max_cases_limit(self):
        """Test max cases limit enforcement."""
        # Create a message with too many cases
        blocks = [f"Load number: {i}\nDRIVER: Driver {i}\nACTION: Action" for i in range(300)]
        text = "\n\n".join(blocks)

        with pytest.raises(ParseError) as exc_info:
            parse_message(text, CaseType.ACCESSORIAL, max_cases=200)
        assert "maximum is 200" in str(exc_info.value)

    def test_block_number_tracking(self):
        """Test that block numbers are tracked correctly."""
        text = """
Load number: 1
DRIVER: A
ACTION: X

Load number: 2
DRIVER: B
ACTION: Y
        """
        successful, failed = parse_message(text, CaseType.ACCESSORIAL)
        assert successful[0]["_block_number"] == 1
        assert successful[1]["_block_number"] == 2


class TestDatetimeNormalization:
    """Test datetime normalization functions."""

    def test_normalize_naive_datetime(self):
        """Test normalizing naive datetime to UTC."""
        naive_dt = datetime(2025, 12, 5, 15, 30)
        result = normalize_datetime_to_utc(naive_dt, "America/Chicago")
        assert result.tzinfo == pytz.UTC
        # Chicago is UTC-6, so 15:30 CST = 21:30 UTC
        assert result.hour == 21

    def test_normalize_aware_datetime(self):
        """Test normalizing timezone-aware datetime."""
        eastern = pytz.timezone("America/New_York")
        aware_dt = eastern.localize(datetime(2025, 12, 5, 15, 30))
        result = normalize_datetime_to_utc(aware_dt)
        assert result.tzinfo == pytz.UTC

    def test_normalize_none(self):
        """Test normalizing None."""
        result = normalize_datetime_to_utc(None)
        assert result is None

    def test_format_for_display(self):
        """Test formatting datetime for display."""
        utc_dt = pytz.UTC.localize(datetime(2025, 12, 5, 21, 30))
        result = format_datetime_for_display(utc_dt, "America/Chicago")
        # Should be converted to Chicago time (UTC-6)
        assert "2025-12-05 15:30:00" in result
        assert "CST" in result or "CDT" in result

    def test_format_none(self):
        """Test formatting None."""
        result = format_datetime_for_display(None)
        assert result == ""


class TestColumnSchema:
    """Test column schema generation."""

    def test_accessorial_schema(self):
        """Test accessorial schema."""
        schema = get_column_schema(CaseType.ACCESSORIAL)
        assert "RowUUID" in schema
        assert "LoadNumber" in schema
        assert "Driver" in schema
        assert "Amount" in schema
        assert "SubmittedByTelegramID" in schema
        assert "ProcessedAtUTC" in schema
        assert "RawText" in schema

    def test_rejection_schema(self):
        """Test rejection schema."""
        schema = get_column_schema(CaseType.REJECTION)
        assert "RowUUID" in schema
        assert "LoadID" in schema
        assert "Driver" in schema
        assert "Status" in schema

    def test_not_our_trailer_schema(self):
        """Test not-our-trailer schema."""
        schema = get_column_schema(CaseType.NOT_OUR_TRAILER)
        assert "RowUUID" in schema
        assert "LoadNumber" in schema
        assert "TrailerNumber" in schema


class TestRealWorldExamples:
    """Test real-world example inputs from the specification."""

    def test_spec_example_accessorial(self):
        """Test the exact example from the specification."""
        text = """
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

---

TEAM: QC-West
BRANCH: Dallas
DSP: SuperDSP
BROKER: FastBroker
Load number: 12346
DRIVER: Jane Roe
LANE: TX->NY
XTRA PAY: no
ACTION: Fuel stop
AMOUNT: 75
Started date: 12/05/2025 09:45 AM
Last updated date: 12/05/2025 10:20 AM
NOTES: Fuel charge
Closed By:
QC Name: Niginaxon
        """
        successful, failed = parse_message(text.strip(), CaseType.ACCESSORIAL)
        assert len(successful) == 2
        assert len(failed) == 0

        # Check first case
        assert successful[0]["team"] == "QC-West"
        assert successful[0]["load_number"] == "12345"
        assert successful[0]["driver"] == "John Doe"
        assert successful[0]["amount"] == 150.0
        assert successful[0]["xtra_pay"] == "Yes"

        # Check second case
        assert successful[1]["load_number"] == "12346"
        assert successful[1]["driver"] == "Jane Roe"
        assert successful[1]["amount"] == 75.0
        assert successful[1]["xtra_pay"] == "No"

    def test_spec_example_with_missing_field(self):
        """Test example where second block is missing required DRIVER."""
        text = """
TEAM: QC-West
Load number: 12345
DRIVER: John Doe
ACTION: Pickup delay
AMOUNT: 150.00

---

TEAM: QC-West
Load number: 12346
ACTION: Fuel stop
AMOUNT: 75
        """
        successful, failed = parse_message(text.strip(), CaseType.ACCESSORIAL)
        assert len(successful) == 1
        assert len(failed) == 1
        assert failed[0][0] == 2
        assert "driver" in failed[0][1].lower()
