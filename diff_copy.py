#!/usr/bin/env python3
"""
Diff Copy Script
Copies files modified after a specific date from source to target directory
with configurable filtering options.
"""

import os
import sys
import json
import shutil
from datetime import datetime
from pathlib import Path


class DiffCopy:
    def __init__(self, config_path='config.json'):
        """Initialize the DiffCopy script with configuration."""
        self.config = self.load_config(config_path)
        self.copied_files = []
        self.skipped_files = []
        self.errors = []

    def load_config(self, config_path):
        """Load and validate configuration from JSON file."""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
        except FileNotFoundError:
            print(f"Error: Configuration file '{config_path}' not found.")
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in configuration file: {e}")
            sys.exit(1)

        # Validate required fields
        required_fields = ['source_dir', 'output_dir', 'day', 'month', 'year']
        for field in required_fields:
            if field not in config:
                print(f"Error: Required field '{field}' missing in config.json")
                sys.exit(1)

        # Validate source directory exists
        if not os.path.exists(config['source_dir']):
            print(f"Error: Source directory does not exist: {config['source_dir']}")
            sys.exit(1)

        # Set defaults for optional fields
        config.setdefault('exclude_dirs', [])
        config.setdefault('exclude_extensions', [])
        config.setdefault('include_extensions', [])
        config.setdefault('exclude_files', [])

        # Normalize extensions to lowercase for case-insensitive matching
        config['exclude_extensions'] = [ext.lower() for ext in config['exclude_extensions']]
        config['include_extensions'] = [ext.lower() for ext in config['include_extensions']]

        return config

    def build_date(self, day, month, year):
        """Build datetime object from day, month, year."""
        try:
            return datetime(year=year, month=month, day=day)
        except ValueError as e:
            print(f"Error: Invalid date - Day: {day}, Month: {month}, Year: {year}")
            print(f"Details: {e}")
            sys.exit(1)

    def should_exclude_directory(self, dir_path):
        """Check if directory should be excluded."""
        dir_name = os.path.basename(dir_path)
        return dir_name in self.config['exclude_dirs']

    def should_copy_file(self, file_path, cutoff_date):
        """Determine if a file should be copied based on filters."""
        # Get file info
        filename = os.path.basename(file_path)
        _, ext = os.path.splitext(filename)
        ext = ext.lower()

        # Check if file is in exclude list
        if filename in self.config['exclude_files']:
            return False, f"Excluded file: {filename}"

        # Check file extension filters
        # If include_extensions is specified, ONLY copy those extensions
        if self.config['include_extensions']:
            if ext not in self.config['include_extensions']:
                return False, f"Extension {ext} not in include list"

        # Check if extension is in exclude list
        if ext in self.config['exclude_extensions']:
            return False, f"Excluded extension: {ext}"

        # Check modification date
        try:
            file_mtime = datetime.fromtimestamp(os.path.getmtime(file_path))
            if file_mtime <= cutoff_date:
                return False, f"Not modified after {cutoff_date.strftime('%Y-%m-%d')}"
        except OSError as e:
            return False, f"Error reading file date: {e}"

        return True, "OK"

    def copy_file_with_structure(self, source_file, source_root, target_root):
        """Copy file preserving directory structure."""
        try:
            # Calculate relative path from source root
            rel_path = os.path.relpath(source_file, source_root)

            # Create target path
            target_file = os.path.join(target_root, rel_path)

            # Create target directory if it doesn't exist
            target_dir = os.path.dirname(target_file)
            os.makedirs(target_dir, exist_ok=True)

            # Copy file (overwrite if exists)
            shutil.copy2(source_file, target_file)

            return True, target_file
        except Exception as e:
            return False, str(e)

    def run(self):
        """Execute the diff copy operation."""
        print("=" * 70)
        print("DIFF COPY SCRIPT")
        print("=" * 70)
        print(f"Source Directory: {self.config['source_dir']}")
        print(f"Output Directory: {self.config['output_dir']}")
        print(f"Modified After: {self.config['year']}-{self.config['month']:02d}-{self.config['day']:02d}")
        print("=" * 70)
        print()

        # Build cutoff date from day, month, year
        cutoff_date = self.build_date(self.config['day'], self.config['month'], self.config['year'])

        # Create output directory if it doesn't exist
        os.makedirs(self.config['output_dir'], exist_ok=True)

        # Walk through source directory
        print("Scanning files...\n")
        files_processed = 0

        for root, dirs, files in os.walk(self.config['source_dir']):
            # Remove excluded directories from dirs list to prevent walking into them
            dirs[:] = [d for d in dirs if not self.should_exclude_directory(os.path.join(root, d))]

            for filename in files:
                file_path = os.path.join(root, filename)
                files_processed += 1

                # Check if file should be copied
                should_copy, reason = self.should_copy_file(file_path, cutoff_date)

                if should_copy:
                    # Copy the file
                    success, result = self.copy_file_with_structure(
                        file_path,
                        self.config['source_dir'],
                        self.config['output_dir']
                    )

                    if success:
                        rel_path = os.path.relpath(file_path, self.config['source_dir'])
                        print(f"✓ Copied: {rel_path}")
                        self.copied_files.append(rel_path)
                    else:
                        print(f"✗ Error copying {filename}: {result}")
                        self.errors.append((filename, result))
                else:
                    self.skipped_files.append((filename, reason))

        # Print summary
        print()
        print("=" * 70)
        print("SUMMARY")
        print("=" * 70)
        print(f"Files Processed: {files_processed}")
        print(f"Files Copied: {len(self.copied_files)}")
        print(f"Files Skipped: {len(self.skipped_files)}")
        print(f"Errors: {len(self.errors)}")
        print("=" * 70)

        if self.errors:
            print("\nErrors encountered:")
            for filename, error in self.errors:
                print(f"  - {filename}: {error}")

        print(f"\nOutput directory: {self.config['output_dir']}")
        print("\nDone!")


def main():
    """Main entry point."""
    # Check for config file
    config_file = 'config.json'

    if len(sys.argv) > 1:
        config_file = sys.argv[1]

    if not os.path.exists(config_file):
        print(f"Error: Configuration file '{config_file}' not found.")
        print("\nUsage: python diff_copy.py [config_file]")
        print("       If no config file specified, uses 'config.json' in current directory")
        sys.exit(1)

    # Run the diff copy
    diff_copy = DiffCopy(config_file)
    diff_copy.run()


if __name__ == '__main__':
    main()
