"""
Google Sheets manager for writing case data with idempotency and deduplication.
"""
import hashlib
import uuid
from typing import List, Dict, Optional, Tuple, Any
from datetime import datetime
import pytz
import gspread
from google.oauth2.service_account import Credentials
import logging

from parser import (
    get_column_schema,
    get_duplicates_schema,
    normalize_datetime_to_utc,
    format_datetime_for_display,
)
from config import Config

logger = logging.getLogger(__name__)


def get_sheet_name_for_case_type(case_type: str) -> str:
    """Map internal case type to actual sheet name."""
    mapping = {
        "accessorial": Config.SHEET_NAME_ACCESSORIAL,
        "rejection": Config.SHEET_NAME_REJECTION,
        "not_our_trailer": Config.SHEET_NAME_NOT_OUR_TRAILER,
    }
    return mapping.get(case_type, case_type)


class SheetsManager:
    """Manages Google Sheets operations with idempotency and deduplication."""

    def __init__(self, spreadsheet_id: str, service_account_info: dict, local_tz: str = "America/Chicago"):
        """Initialize the sheets manager."""
        self.spreadsheet_id = spreadsheet_id
        self.local_tz = local_tz

        # Set up credentials with required scopes
        scopes = [
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive.file',
        ]

        creds = Credentials.from_service_account_info(service_account_info, scopes=scopes)
        self.client = gspread.authorize(creds)
        self.spreadsheet = None

        # Cache for existing row UUIDs (for deduplication)
        self._uuid_cache: Dict[str, Dict[str, int]] = {}

    def connect(self):
        """Connect to the spreadsheet."""
        try:
            self.spreadsheet = self.client.open_by_key(self.spreadsheet_id)
            logger.info(f"Connected to spreadsheet: {self.spreadsheet.title}")
        except gspread.exceptions.SpreadsheetNotFound:
            raise ValueError(f"Spreadsheet not found: {self.spreadsheet_id}")
        except Exception as e:
            raise ValueError(f"Failed to connect to spreadsheet: {e}")

    def get_or_create_worksheet(self, sheet_name: str, schema: List[str]) -> gspread.Worksheet:
        """Get or create a worksheet with the specified schema."""
        try:
            worksheet = self.spreadsheet.worksheet(sheet_name)
            logger.info(f"Found existing worksheet: {sheet_name}")
        except gspread.exceptions.WorksheetNotFound:
            logger.info(f"Creating new worksheet: {sheet_name}")
            worksheet = self.spreadsheet.add_worksheet(title=sheet_name, rows=1000, cols=len(schema))
            # Set header row
            worksheet.append_row(schema)

        return worksheet

    def verify_and_update_schema(self, sheet_name: str, expected_schema: List[str]) -> Tuple[bool, List[str]]:
        """
        Verify that a worksheet has the expected schema.
        If columns are missing, add them (safe operation).
        Returns (success, list of changes made).
        """
        worksheet = self.get_or_create_worksheet(sheet_name, expected_schema)
        changes = []

        try:
            # Get current header row
            current_headers = worksheet.row_values(1)

            # Check for missing columns
            missing_columns = [col for col in expected_schema if col not in current_headers]

            if missing_columns:
                logger.info(f"Adding missing columns to {sheet_name}: {missing_columns}")

                # Check if we need to resize the worksheet
                next_col = len(current_headers) + 1
                required_cols = next_col + len(missing_columns) - 1
                current_cols = worksheet.col_count

                if required_cols > current_cols:
                    logger.info(f"Resizing worksheet from {current_cols} to {required_cols} columns")
                    worksheet.resize(rows=worksheet.row_count, cols=required_cols)
                    changes.append(f"Resized sheet to {required_cols} columns")

                # Append missing columns to the header row
                for i, col in enumerate(missing_columns):
                    worksheet.update_cell(1, next_col + i, col)
                    changes.append(f"Added column: {col}")

            # Warn about extra columns (don't remove them - could have data)
            extra_columns = [col for col in current_headers if col and col not in expected_schema]
            if extra_columns:
                logger.warning(f"Worksheet {sheet_name} has unexpected columns: {extra_columns}")
                changes.append(f"Warning: Found unexpected columns: {', '.join(extra_columns)}")

            return True, changes

        except Exception as e:
            logger.error(f"Failed to verify schema for {sheet_name}: {e}")
            return False, [f"Error: {str(e)}"]

    def compute_row_uuid(self, case_data: Dict[str, Any], case_type: str) -> str:
        """
        Compute a stable UUID for a case based on its content.
        This is used for deduplication.
        """
        # Build a canonical string from key fields
        key_parts = [case_type]

        # Include key identifiers based on case type
        if case_type == "accessorial":
            key_parts.extend([
                str(case_data.get("load_number", "")),
                str(case_data.get("driver", "")),
                str(case_data.get("action", "")),
                str(case_data.get("amount", "")),
            ])
        elif case_type == "rejection":
            key_parts.extend([
                str(case_data.get("load_id", "")),
                str(case_data.get("driver", "")),
                str(case_data.get("status", "")),
            ])
        elif case_type == "not_our_trailer":
            key_parts.extend([
                str(case_data.get("load_number", "")),
                str(case_data.get("trailer_number", "")),
                str(case_data.get("driver", "")),
            ])

        # Include timestamp if available (to allow multiple submissions of the same load with different timestamps)
        timestamp_fields = ["timestamp", "started_date", "drop_date"]
        for field in timestamp_fields:
            if field in case_data and case_data[field]:
                key_parts.append(str(case_data[field]))
                break

        # Create hash
        canonical = "|".join(key_parts).lower()
        hash_hex = hashlib.sha256(canonical.encode()).hexdigest()

        return f"{case_type[:3]}-{hash_hex[:16]}"

    def check_duplicate(self, row_uuid: str, case_type: str) -> Optional[int]:
        """
        Check if a row UUID already exists in the sheet.
        Returns the row number if found, None otherwise.
        Uses caching to avoid repeated API calls.
        """
        # Check cache first
        if case_type not in self._uuid_cache:
            self._load_uuid_cache(case_type)

        return self._uuid_cache[case_type].get(row_uuid)

    def _load_uuid_cache(self, case_type: str):
        """Load all UUIDs from a sheet into the cache."""
        schema = get_column_schema(case_type)
        sheet_name = get_sheet_name_for_case_type(case_type)
        worksheet = self.get_or_create_worksheet(sheet_name, schema)

        self._uuid_cache[case_type] = {}

        try:
            # Get all values from the RowUUID column (first column)
            all_values = worksheet.get_all_values()

            # Find the RowUUID column index
            if not all_values:
                return

            headers = all_values[0]
            if "RowUUID" not in headers:
                logger.warning(f"RowUUID column not found in {case_type}")
                return

            uuid_col_idx = headers.index("RowUUID")

            # Build cache (skip header row)
            for row_idx, row in enumerate(all_values[1:], 2):  # Start at row 2
                if len(row) > uuid_col_idx and row[uuid_col_idx]:
                    self._uuid_cache[case_type][row[uuid_col_idx]] = row_idx

            logger.info(f"Loaded {len(self._uuid_cache[case_type])} UUIDs from {case_type} sheet")

        except Exception as e:
            logger.error(f"Failed to load UUID cache for {case_type}: {e}")

    def prepare_row_data(
        self,
        case_data: Dict[str, Any],
        case_type: str,
        telegram_user_id: int,
        telegram_username: str,
        telegram_chat_id: int,
        telegram_message_id: int,
        row_uuid: Optional[str] = None,
        duplicate_of: Optional[str] = None,
    ) -> List[Any]:
        """
        Prepare a row of data for insertion into the sheet.
        Maps parsed case data to the sheet schema.
        Only fills user-visible columns based on parsed data.
        """
        schema = get_column_schema(case_type)
        row = []

        for col in schema:
            value = None

            # Get the field name from column mapping
            field_name = self._column_to_field_name(col, case_type)

            if field_name and field_name in case_data:
                raw_value = case_data[field_name]

                # Format datetime values
                if isinstance(raw_value, datetime):
                    utc_value = normalize_datetime_to_utc(raw_value, self.local_tz)
                    value = utc_value.strftime("%Y-%m-%d %H:%M:%S") if utc_value else ""
                else:
                    value = raw_value

            row.append(value if value is not None else "")

        return row

    def _column_to_field_name(self, column_name: str, case_type: str) -> str:
        """
        Convert a column name to its corresponding field name in parsed data.
        Maps sheet column headers to the parsed field names from case_data.
        """
        # Direct mapping of column names to parsed field names
        column_mapping = {
            # ACCESSORIAL mappings
            "TEAM": "team",
            "BRANCH": "branch",
            "DSP": "dsp",
            "BROKER": "broker",
            "Load number": "load_number",
            "DRIVER": "driver",
            "LANE": "lane",
            "XTRA PAY": "xtra_pay",
            "ACTION": "action",
            "AMOUNT": "amount",
            "Started date": "started_date",
            "Last updated date": "last_updated_date",
            "NOTES": "notes",
            "Closed By": "closed_by",
            "QC Name": "qc_name",

            # REJECTION mappings
            "OPS": "ops",
            "LOAD ID": "load_id",
            "DRV TYPE": "drv_type",
            "STATUS": "status",
            "REASON": "reason",
            "TIMESTAMP": "timestamp",
            "PU APPT": "pu_appt",

            # NOT OUR TRAILER mappings
            "Team": "team",
            "Branch OPS": "branch_ops",
            "Driver": "driver",
            "Trailer owner": "trailer_owner",
            "Trailer number": "trailer_number",
            "Drop Location": "drop_location",
            "Drop Date": "drop_date",
            "Status": "status",
        }

        return column_mapping.get(column_name, "")

    def insert_cases(
        self,
        cases: List[Dict[str, Any]],
        case_type: str,
        telegram_user_id: int,
        telegram_username: str,
        telegram_chat_id: int,
        telegram_message_id: int,
    ) -> Tuple[List[str], List[str]]:
        """
        Insert multiple cases into the sheet.
        No duplicate checking - all cases are inserted.

        Returns:
            Tuple of (inserted_count, duplicate_count) - duplicates always 0
        """
        schema = get_column_schema(case_type)
        sheet_name = get_sheet_name_for_case_type(case_type)
        worksheet = self.get_or_create_worksheet(sheet_name, schema)

        rows_to_insert = []

        for case in cases:
            # Prepare row for insertion
            row_data = self.prepare_row_data(
                case,
                case_type,
                telegram_user_id,
                telegram_username,
                telegram_chat_id,
                telegram_message_id,
            )
            rows_to_insert.append(row_data)

        # Batch insert
        if rows_to_insert:
            try:
                worksheet.append_rows(rows_to_insert, value_input_option='USER_ENTERED')
                logger.info(f"Inserted {len(rows_to_insert)} rows into {case_type}")
            except Exception as e:
                logger.error(f"Failed to insert rows: {e}")
                raise

        # Return counts (no duplicates since we don't check)
        return [str(i) for i in range(len(rows_to_insert))], []

    def _log_duplicate(
        self,
        row_uuid: str,
        original_uuid: str,
        case_type: str,
        telegram_user_id: int,
        telegram_username: str,
        telegram_message_id: int,
        raw_text: str,
    ):
        """Log a duplicate submission to the duplicates sheet."""
        schema = get_duplicates_schema()
        worksheet = self.get_or_create_worksheet(Config.SHEET_NAME_DUPLICATES, schema)

        now_utc = datetime.now(pytz.UTC)
        now_local = format_datetime_for_display(now_utc, self.local_tz)

        row = [
            row_uuid,
            original_uuid,
            case_type,
            now_utc.strftime("%Y-%m-%d %H:%M:%S"),
            now_local,
            telegram_user_id,
            telegram_username,
            telegram_message_id,
            raw_text,
        ]

        try:
            worksheet.append_row(row, value_input_option='USER_ENTERED')
        except Exception as e:
            logger.error(f"Failed to log duplicate: {e}")

    def get_stats(self, hours: int = 24) -> Dict[str, int]:
        """
        Get statistics for the last N hours.
        Returns counts of rows inserted and duplicates detected.
        """
        cutoff_time = datetime.now(pytz.UTC) - pytz.timedelta(hours=hours)
        cutoff_str = cutoff_time.strftime("%Y-%m-%d %H:%M:%S")

        stats = {
            "rows_inserted": 0,
            "duplicates_detected": 0,
        }

        # Count rows in each case sheet
        for case_type in ["accessorial", "rejection", "not_our_trailer"]:
            try:
                schema = get_column_schema(case_type)
                sheet_name = get_sheet_name_for_case_type(case_type)
                worksheet = self.get_or_create_worksheet(sheet_name, schema)
                all_values = worksheet.get_all_values()

                if len(all_values) < 2:
                    continue

                headers = all_values[0]
                if "ProcessedAtUTC" not in headers:
                    continue

                time_col_idx = headers.index("ProcessedAtUTC")

                for row in all_values[1:]:
                    if len(row) > time_col_idx and row[time_col_idx]:
                        if row[time_col_idx] >= cutoff_str:
                            stats["rows_inserted"] += 1

            except Exception as e:
                logger.error(f"Failed to get stats for {case_type}: {e}")

        # Count duplicates
        try:
            schema = get_duplicates_schema()
            worksheet = self.get_or_create_worksheet(Config.SHEET_NAME_DUPLICATES, schema)
            all_values = worksheet.get_all_values()

            if len(all_values) >= 2:
                headers = all_values[0]
                if "DetectedAtUTC" in headers:
                    time_col_idx = headers.index("DetectedAtUTC")

                    for row in all_values[1:]:
                        if len(row) > time_col_idx and row[time_col_idx]:
                            if row[time_col_idx] >= cutoff_str:
                                stats["duplicates_detected"] += 1

        except Exception as e:
            logger.error(f"Failed to get duplicate stats: {e}")

        return stats


import re
