# Diff Script Implementation Plan

## Overview
A Python script that copies modified files from a source directory to a target directory based on modification date, with configurable filters for directories, file types, and specific files.

## Features

### Core Functionality
1. **Date-based Filtering**: Copy only files modified after a specified date
2. **Directory Structure Preservation**: Maintain the original folder hierarchy in target
3. **Overwrite Support**: Replace existing files in target directory
4. **Configurable Filters**:
   - Exclude specific directories
   - Exclude certain file types/extensions
   - Include only certain file types/extensions
   - Exclude specific files by name or path

### Configuration
All settings will be stored in a JSON configuration file (`config.json`) for easy modification without code changes.

## Configuration File Structure

```json
{
  "source_dir": "C:/path/to/source",
  "output_dir": "C:/path/to/output",
  "modified_after_date": "2024-01-01",
  "exclude_dirs": [
    "node_modules",
    ".git",
    "dist",
    "build",
    "__pycache__"
  ],
  "exclude_extensions": [
    ".log",
    ".tmp",
    ".cache"
  ],
  "include_extensions": [
    ".py",
    ".js",
    ".ts",
    ".jsx",
    ".tsx",
    ".html",
    ".css",
    ".json"
  ],
  "exclude_files": [
    "package-lock.json",
    "yarn.lock",
    ".env.local"
  ]
}
```

## Script Workflow

1. **Load Configuration**
   - Read and parse `config.json`
   - Validate required fields (source_dir, output_dir, modified_after_date)
   - Convert date string to datetime object

2. **Scan Source Directory**
   - Walk through all files and subdirectories
   - Skip excluded directories during traversal
   - For each file found:
     - Check if directory should be excluded
     - Check modification date
     - Check file extension filters
     - Check specific file exclusions

3. **Filter Files**
   - Modified after specified date: `file_mtime > cutoff_date`
   - Not in excluded directories
   - Extension matches include list (if specified)
   - Extension not in exclude list
   - Filename not in exclude list

4. **Copy Files**
   - Calculate relative path from source
   - Create target path preserving directory structure
   - Create necessary subdirectories in target
   - Copy file to target location
   - Overwrite if file exists

5. **Report Results**
   - Display summary of copied files
   - Show total files processed
   - Show any errors encountered

## File Structure

```
diffscript/
├── config.json          # Configuration file
├── diff_copy.py         # Main script
├── PLAN.md             # This plan document
└── README.md           # Usage instructions (to be created)
```

## Implementation Steps

### Step 1: Create Configuration File
- Create `config.json` with template structure
- Add comments/documentation for each field

### Step 2: Implement Main Script
- Import required modules (os, shutil, json, datetime, pathlib)
- Create function to load and validate config
- Create function to parse date string
- Create function to check if file should be copied
- Create function to copy file with directory structure
- Implement main logic with error handling

### Step 3: Add Logging and Output
- Display script progress
- Show each file being copied
- Summary statistics at end
- Error handling and user-friendly messages

### Step 4: Testing
- Test with sample directory structure
- Verify date filtering works correctly
- Test all filter types (dirs, extensions, files)
- Verify overwrite functionality
- Test edge cases (empty dirs, missing config, etc.)

## Configuration Options Explained

### `modified_after_date`
- Format: `YYYY-MM-DD` or `YYYY-MM-DD HH:MM:SS`
- Files modified after this date/time will be copied
- Example: `"2024-12-01"` or `"2024-12-01 14:30:00"`

### `exclude_dirs`
- Directory names to skip (not full paths)
- Matching is done on directory name only
- Example: `["node_modules", ".git", "dist"]`

### `exclude_extensions`
- File extensions to skip (include the dot)
- Case-insensitive matching
- Example: `[".log", ".tmp", ".pyc"]`

### `include_extensions`
- If specified, ONLY these extensions will be copied
- Overrides exclude_extensions
- If empty/not specified, all extensions allowed (except excluded)
- Example: `[".py", ".js", ".ts"]`

### `exclude_files`
- Specific filenames to skip (exact match)
- Can be just filename or relative path
- Example: `["config.local.json", "secrets.env"]`

## Advanced Features (Optional Enhancements)

### Phase 2 (Future)
- Dry-run mode to preview what would be copied
- Generate a manifest/log file of copied files
- Support for regex patterns in filters
- Compression option for output
- Incremental copy (track what was already copied)
- Email notification when complete
- Progress bar for large operations

## Error Handling

- Missing source directory: Clear error message
- Missing target directory: Create it automatically
- Permission errors: Skip file and log error
- Invalid config: Show which field is invalid
- Invalid date format: Show expected format

## Usage Example

```bash
# Run the script
python diff_copy.py

# The script will:
# 1. Read config.json
# 2. Find all modified files matching criteria
# 3. Copy them to output directory
# 4. Show progress and summary
```

## Success Criteria

- Script successfully copies only modified files
- All filter types work correctly
- Directory structure is preserved
- Files are overwritten when they exist
- Clear output showing what was copied
- No errors with valid configuration
- Easy to modify configuration without touching code
