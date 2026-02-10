# Automated Attendance Tracker Setup

## Overview
This project provides an automated shell script to bootstrap a Student Attendance Tracker application. It demonstrates Infrastructure as Code (IaC) principles by automating project setup, configuration, and environment validation.

## Project Structure
```
Summative_Assignment/
├── setup_project.sh          # Deployment automation script
├── source_files/             # Original application files
│   ├── attendance_checker.py
│   ├── Helpers/
│   │   ├── assets.csv
│   │   └── config.json
│   └── reports/
│       └── reports.log
└── README.md
```

## Features
- **Automated Directory Creation**: Creates complete project structure with one command
- **Dynamic Configuration**: Customize attendance thresholds via command-line prompts
- **Signal Handling**: Gracefully handles interruptions (Ctrl+C) by archiving incomplete setups
- **Environment Validation**: Checks for Python3 installation and verifies directory structure
- **Stream Editing**: Uses `sed` to modify configuration files in-place

## Prerequisites
- Bash shell (Linux/macOS/WSL/Git Bash on Windows)
- `tar` command (for archiving)
- Python 3.x (for running the attendance checker)

## Usage

### Basic Setup
```bash
bash setup_project.sh
```

### Step-by-Step Process
1. **Run the script**:
   ```bash
   bash setup_project.sh
   ```

2. **Enter project identifier** when prompted:
   ```
   Enter project identifier: demo
   ```
   This creates a directory named `attendance_tracker_demo`

3. **Configure thresholds** (optional):
   ```
   Do you want to update attendance thresholds? (y/n): y
   Enter Warning threshold (default 75): 80
   Enter Failure threshold (default 50): 60
   ```

4. **Review validation results**: The script checks for Python3 and verifies the directory structure

5. **Run the application**:
   ```bash
   cd attendance_tracker_demo
   python3 attendance_checker.py
   ```

## Triggering the Archive Feature

The archive feature activates when you interrupt the setup process:

1. **Start the setup**:
   ```bash
   bash setup_project.sh
   ```

2. **Press Ctrl+C** during execution (e.g., while being prompted for input)

3. **Result**: 
   - The script creates an archive: `attendance_tracker_{input}_archive.tar.gz`
   - The incomplete directory is automatically deleted
   - A clean workspace is maintained

### Extracting an Archive
```bash
tar -xzf attendance_tracker_demo_archive.tar.gz
```

## Generated Project Structure
```
attendance_tracker_{input}/
├── attendance_checker.py    # Main application logic
├── Helpers/
│   ├── assets.csv          # Student attendance data
│   └── config.json         # Configuration settings
└── reports/
    └── reports.log         # Generated attendance reports
```

## Configuration

### config.json
```json
{
    "thresholds": {
        "warning": 75,    // Warning threshold percentage
        "failure": 50     // Failure threshold percentage
    },
    "run_mode": "live",   // "live" or "dry_run"
    "total_sessions": 15  // Total number of sessions
}
```

### assets.csv
Contains student data with columns:
- Email
- Names
- Attendance Count
- Absence Count

## How It Works

1. **Directory Creation**: Creates parent directory and subdirectories (Helpers/, reports/)
2. **File Copying**: Copies source files from source_files/ directory
3. **Configuration**: Prompts user for custom thresholds and updates config.json using `sed`
4. **Signal Trap**: Catches SIGINT (Ctrl+C) and archives incomplete setup
5. **Validation**: Checks Python3 installation and verifies directory structure

## Technical Details

### Signal Handling
The script uses `trap` to catch SIGINT signals:
```bash
trap cleanup_on_interrupt SIGINT
```

### Stream Editing
Uses `sed` for in-place JSON modification:
```bash
sed -i "s/\"warning\": [0-9]*/\"warning\": $WARNING_THRESHOLD/" config.json
```

### Environment Check
Validates Python3 installation:
```bash
python3 --version
```

## Benefits of This Approach

- **Reproducibility**: Same setup across all environments
- **Efficiency**: 2-second automated setup vs. 10-minute manual process
- **Reliability**: Eliminates human error in directory/file creation
- **Professional**: Follows industry-standard IaC practices
- **Separation of Concerns**: Source files remain unchanged; script only deploys

## Troubleshooting

### Python3 Not Found
If you see the warning "python3 is not installed":
- **Linux/macOS**: `sudo apt install python3` or `brew install python3`
- **Windows**: Download from [python.org](https://www.python.org/downloads/)

### Permission Denied
Make the script executable:
```bash
chmod +x setup_project.sh
```

### sed Command Issues on macOS
macOS requires a backup extension for `sed -i`. The script handles this automatically.

## Author
Created as part of the Automated Project Bootstrapping & Process Management assignment.

## License
Educational project - free to use and modify.
