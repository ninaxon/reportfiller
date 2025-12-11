#!/bin/bash
# Script to verify and update Google Sheets schemas

set -e

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}Google Sheets Schema Migration Tool${NC}"

# Check if .env file exists
if [ ! -f .env ]; then
    echo -e "${RED}Error: .env file not found${NC}"
    echo -e "${YELLOW}Please copy .env.example to .env and fill in your credentials${NC}"
    exit 1
fi

# Load environment variables
export $(cat .env | grep -v '^#' | xargs)

# Create a Python script to run the migration
cat > /tmp/migrate_schema.py << 'EOF'
import sys
import os

# Change to the project directory
os.chdir('/Users/niginajuraeva/Documents/reportfiller')
sys.path.insert(0, '/Users/niginajuraeva/Documents/reportfiller')

from config import Config
from sheets_manager import SheetsManager, get_sheet_name_for_case_type
from parser import get_column_schema, get_duplicates_schema, CaseType

def main():
    # Validate configuration
    errors = Config.validate()
    if errors:
        print("Configuration errors:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print("Configuration validated")

    # Initialize sheets manager
    try:
        service_account_info = Config.get_service_account_info()
        sheets = SheetsManager(
            Config.GOOGLE_SHEETS_SPREADSHEET_ID,
            service_account_info,
            Config.LOCAL_TIMEZONE,
        )
        sheets.connect()
        print(f"Connected to spreadsheet: {sheets.spreadsheet.title}")
    except Exception as e:
        print(f"Failed to connect to Google Sheets: {e}")
        return 1

    # Verify and update schemas
    all_changes = []

    case_types = [
        (CaseType.ACCESSORIAL, "Accessorial"),
        (CaseType.REJECTION, "Rejection"),
        (CaseType.NOT_OUR_TRAILER, "Not Our Trailer"),
    ]

    for case_type, display_name in case_types:
        print(f"\nVerifying {display_name} sheet...")
        schema = get_column_schema(case_type)
        sheet_name = get_sheet_name_for_case_type(case_type)

        try:
            success, changes = sheets.verify_and_update_schema(sheet_name, schema)

            if changes:
                print(f"  Changes made:")
                for change in changes:
                    print(f"    - {change}")
                all_changes.extend(changes)
            else:
                print(f"  ✓ Schema is up to date")

        except Exception as e:
            print(f"  ✗ Error: {e}")
            return 1

    # Verify duplicates sheet
    print(f"\nVerifying Duplicates tracking sheet...")
    dup_schema = get_duplicates_schema()

    try:
        success, changes = sheets.verify_and_update_schema(Config.SHEET_NAME_DUPLICATES, dup_schema)

        if changes:
            print(f"  Changes made:")
            for change in changes:
                print(f"    - {change}")
            all_changes.extend(changes)
        else:
            print(f"  ✓ Schema is up to date")

    except Exception as e:
        print(f"  ✗ Error: {e}")
        return 1

    # Summary
    print("\n" + "="*50)
    if all_changes:
        print(f"Schema migration complete. {len(all_changes)} changes made.")
    else:
        print("All schemas are up to date. No changes needed.")
    print("="*50)

    return 0

if __name__ == "__main__":
    sys.exit(main())
EOF

# Run the migration script
python3 /tmp/migrate_schema.py

# Clean up
rm /tmp/migrate_schema.py
