"""
Robust parsing module for extracting case data from Telegram messages.
Handles multiple cases in a single message, field normalization, and validation.
"""
import re
from typing import List, Dict, Optional, Tuple, Any
from datetime import datetime
from decimal import Decimal, InvalidOperation
import pytz
from dateutil import parser as date_parser
import logging

logger = logging.getLogger(__name__)


class CaseType:
    """Enum-like class for case types."""
    ACCESSORIAL = "accessorial"
    REJECTION = "rejection"
    NOT_OUR_TRAILER = "not_our_trailer"


class ParseError(Exception):
    """Custom exception for parsing errors."""
    pass


# Field mappings: canonical name -> list of accepted variations (case-insensitive)
FIELD_MAPPINGS = {
    "accessorial": {
        "team": ["team"],
        "branch": ["branch"],
        "dsp": ["dsp"],
        "broker": ["broker"],
        "load_number": ["load number", "load_number", "loadnumber", "load id", "load_id"],
        "driver": ["driver", "drv"],
        "lane": ["lane"],
        "xtra_pay": ["xtra pay", "xtra_pay", "xtrapay", "extra pay", "extra_pay"],
        "action": ["action"],
        "amount": ["amount"],
        "started_date": ["started date", "started_date", "start date", "start_date"],
        "last_updated_date": ["last updated date", "last_updated_date", "updated date", "updated_date"],
        "notes": ["notes", "note"],
        "closed_by": ["closed by", "closed_by", "closedby"],
        "qc_name": ["qc name", "qc_name", "qcname", "qc"],
    },
    "rejection": {
        "ops": ["ops"],
        "dsp": ["dsp"],
        "broker": ["broker"],
        "load_id": ["load id", "load_id", "loadid", "load number", "load_number"],
        "driver": ["driver", "drv"],
        "drv_type": ["drv type", "drv_type", "driver type", "driver_type"],
        "status": ["status"],
        "reason": ["reason"],
        "timestamp": ["timestamp", "time"],
        "pu_appt": ["pu appt", "pu_appt", "puappt", "pickup appt", "pickup_appt"],
    },
    "not_our_trailer": {
        "team": ["team"],
        "branch_ops": ["branch ops", "branch_ops", "branchops", "ops", "branch"],
        "dsp": ["dsp"],
        "load_number": ["load number", "load_number", "loadnumber", "load id", "load_id"],
        "driver": ["driver", "drv"],
        "trailer_owner": ["trailer owner", "trailer_owner", "trailerowner", "owner"],
        "trailer_number": ["trailer number", "trailer_number", "trailernumber", "trailer"],
        "drop_location": ["drop location", "drop_location", "droplocation", "location"],
        "drop_date": ["drop date", "drop_date", "dropdate", "date"],
        "status": ["status"],
    }
}


# Required fields for each case type
REQUIRED_FIELDS = {
    "accessorial": ["load_number", "driver", "action"],
    "rejection": ["load_id", "driver", "status"],
    "not_our_trailer": ["load_number", "driver", "trailer_number"],
}


def split_message_into_blocks(text: str) -> List[str]:
    """
    Split a message into individual case blocks.
    Blocks can be separated by:
    - One or more blank lines
    - Lines containing only '---' or similar separators
    - Any combination of the above
    """
    # Replace various separator patterns with a unique marker
    separator_pattern = r'^[\s\-_=]+$'
    lines = text.split('\n')

    blocks = []
    current_block = []

    for line in lines:
        stripped = line.strip()

        # Check if this is a separator or blank line
        if not stripped or re.match(separator_pattern, stripped):
            if current_block:
                # End current block
                blocks.append('\n'.join(current_block))
                current_block = []
        else:
            current_block.append(line)

    # Don't forget the last block
    if current_block:
        blocks.append('\n'.join(current_block))

    return [block.strip() for block in blocks if block.strip()]


def normalize_field_name(field_name: str, case_type: str) -> Optional[str]:
    """
    Normalize a field name to its canonical form.
    Handles case-insensitivity, extra spaces, and punctuation.
    """
    # Remove extra punctuation and whitespace
    cleaned = re.sub(r'[:\s]+$', '', field_name.strip().lower())
    cleaned = re.sub(r'\s+', ' ', cleaned)

    # Look up in field mappings
    mappings = FIELD_MAPPINGS.get(case_type, {})
    for canonical, variations in mappings.items():
        if cleaned in [v.lower() for v in variations]:
            return canonical

    return None


def parse_field_value(field_name: str, value: str, case_type: str) -> Any:
    """
    Parse and normalize a field value based on the field name and type.
    """
    value = value.strip()

    # Handle empty values
    if not value:
        return None

    # Amount fields - convert to decimal
    if field_name == "amount":
        try:
            # Remove currency symbols and commas
            cleaned = re.sub(r'[$,]', '', value)
            return float(Decimal(cleaned))
        except (InvalidOperation, ValueError):
            raise ParseError(f"Invalid amount format: {value}")

    # Date/timestamp fields
    date_fields = {
        "started_date", "last_updated_date", "timestamp", "pu_appt", "drop_date"
    }
    if field_name in date_fields:
        return parse_datetime(value)

    # Boolean-like fields
    if field_name == "xtra_pay":
        lower_val = value.lower()
        if lower_val in ["yes", "y", "true", "1"]:
            return "Yes"
        elif lower_val in ["no", "n", "false", "0"]:
            return "No"
        return value

    # Default: return as string
    return value


def parse_datetime(value: str) -> Optional[datetime]:
    """
    Parse a datetime string in various formats.
    Attempts to handle:
    - ISO format (2025-12-05T09:30:00)
    - US format (12/05/2025 09:30 AM)
    - European format (05/12/2025 09:30)
    - Simple date (2025-12-05)
    - Natural language (Jan 2 2025 15:04)
    """
    if not value or not value.strip():
        return None

    value = value.strip()

    try:
        # Try dateutil parser (handles most formats)
        parsed = date_parser.parse(value, fuzzy=False)
        return parsed
    except (ValueError, date_parser.ParserError):
        logger.warning(f"Could not parse datetime: {value}")
        return None


def parse_case_block(block: str, case_type: str) -> Dict[str, Any]:
    """
    Parse a single case block into a dictionary of field values.
    """
    result = {}
    errors = []

    # Split into lines and parse key-value pairs
    lines = block.split('\n')

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Look for key: value pattern
        match = re.match(r'^([^:]+?):\s*(.*)$', line)
        if not match:
            continue

        raw_key, raw_value = match.groups()
        canonical_key = normalize_field_name(raw_key, case_type)

        if not canonical_key:
            # Unknown field - log but don't fail
            logger.debug(f"Unknown field '{raw_key}' in {case_type} case")
            continue

        try:
            parsed_value = parse_field_value(canonical_key, raw_value, case_type)
            result[canonical_key] = parsed_value
        except ParseError as e:
            errors.append(f"{canonical_key}: {str(e)}")

    # Check required fields
    required = REQUIRED_FIELDS.get(case_type, [])
    missing = [field for field in required if field not in result or result[field] is None]

    if missing:
        errors.append(f"Missing required fields: {', '.join(missing)}")

    if errors:
        raise ParseError("; ".join(errors))

    # Store the raw text for auditing
    result['_raw_text'] = block

    return result


def parse_message(text: str, case_type: str, max_cases: int = 200) -> Tuple[List[Dict[str, Any]], List[Tuple[int, str]]]:
    """
    Parse a message containing one or more cases.

    Returns:
        Tuple of (successful_cases, failed_cases)
        - successful_cases: List of parsed case dictionaries
        - failed_cases: List of (block_number, error_message) tuples
    """
    blocks = split_message_into_blocks(text)

    if len(blocks) > max_cases:
        raise ParseError(f"Message contains {len(blocks)} cases, but maximum is {max_cases}")

    successful = []
    failed = []

    for i, block in enumerate(blocks, 1):
        try:
            parsed = parse_case_block(block, case_type)
            parsed['_block_number'] = i
            successful.append(parsed)
        except ParseError as e:
            failed.append((i, str(e)))
            logger.warning(f"Failed to parse block {i}: {e}")

    return successful, failed


def normalize_datetime_to_utc(dt: Optional[datetime], local_tz: str = "America/Chicago") -> Optional[datetime]:
    """
    Convert a datetime to UTC.
    If the datetime is naive (no timezone), assume it's in the local timezone.
    """
    if dt is None:
        return None

    # If naive, localize to the configured timezone
    if dt.tzinfo is None:
        local_timezone = pytz.timezone(local_tz)
        dt = local_timezone.localize(dt)

    # Convert to UTC
    return dt.astimezone(pytz.UTC)


def format_datetime_for_display(dt: Optional[datetime], local_tz: str = "America/Chicago") -> str:
    """
    Format a UTC datetime for display in the local timezone.
    """
    if dt is None:
        return ""

    # Ensure it's in UTC
    if dt.tzinfo is None:
        dt = pytz.UTC.localize(dt)

    # Convert to local timezone
    local_timezone = pytz.timezone(local_tz)
    local_dt = dt.astimezone(local_timezone)

    return local_dt.strftime("%Y-%m-%d %H:%M:%S %Z")


def get_column_schema(case_type: str) -> List[str]:
    """
    Get the canonical column schema for a case type.
    Returns column names in the order they should appear in the sheet.
    Only includes user-visible columns - no system/audit columns.
    """
    schemas = {
        "accessorial": [
            "TEAM",          # Column A
            "BRANCH",        # Column B
            "DSP",           # Column C
            "BROKER",        # Column D
            "Load number",   # Column E
            "DRIVER",        # Column F
            "LANE",          # Column G
            "XTRA PAY",      # Column H
            "ACTION",        # Column I
            "AMOUNT",        # Column J
            "Started date",  # Column K
            "Last updated date",  # Column L
            "NOTES",         # Column M
            "Closed By",     # Column N
            "QC Name",       # Column O
        ],
        "rejection": [
            "OPS",           # Column A
            "DSP",           # Column B
            "BROKER",        # Column C
            "LOAD ID",       # Column D
            "DRIVER",        # Column E
            "DRV TYPE",      # Column F
            "STATUS",        # Column G
            "REASON",        # Column H
            "TIMESTAMP",     # Column I
            "PU APPT",       # Column J
        ],
        "not_our_trailer": [
            "Team",          # Column A
            "Branch OPS",    # Column B
            "DSP",           # Column C
            "Load number",   # Column D
            "Driver",        # Column E
            "Trailer owner", # Column F
            "Trailer number",# Column G
            "Drop Location", # Column H
            "Drop Date",     # Column I
            "Status",        # Column J
        ],
    }

    return schemas.get(case_type, [])


def get_duplicates_schema() -> List[str]:
    """Get the schema for the duplicates tracking sheet."""
    return [
        "DuplicateRowUUID",
        "OriginalRowUUID",
        "CaseType",
        "DetectedAtUTC",
        "DetectedAtLocal",
        "SubmittedByTelegramID",
        "SubmittedByName",
        "TelegramMessageID",
        "RawText",
    ]
