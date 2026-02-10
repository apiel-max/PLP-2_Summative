#!/bin/bash

# Global variables
PROJECT_NAME=""
PROJECT_DIR=""

# Trap function for SIGINT (Ctrl+C)
cleanup_on_interrupt() {
    echo ""
    echo "⚠️  Setup interrupted! Archiving current state..."
    
    if [ -d "$PROJECT_DIR" ]; then
        ARCHIVE_NAME="${PROJECT_NAME}_archive.tar.gz"
        tar -czf "$ARCHIVE_NAME" "$PROJECT_DIR" 2>/dev/null
        echo "✓ Archive created: $ARCHIVE_NAME"
        
        rm -rf "$PROJECT_DIR"
        echo "✓ Incomplete directory removed"
    fi
    
    echo "Exiting..."
    exit 1
}

# Set trap for SIGINT
trap cleanup_on_interrupt SIGINT

# Main script
echo "=== Attendance Tracker Project Setup ==="
echo ""

# Get project name
read -p "Enter project identifier: " USER_INPUT
PROJECT_NAME="attendance_tracker_${USER_INPUT}"
PROJECT_DIR="$PROJECT_NAME"

echo ""
echo "Creating project: $PROJECT_NAME"

# Create directory structure
mkdir -p "$PROJECT_DIR/Helpers"
mkdir -p "$PROJECT_DIR/reports"

# Copy source files
cp source_files/attendance_checker.py "$PROJECT_DIR/"
cp source_files/Helpers/assets.csv "$PROJECT_DIR/Helpers/"
cp source_files/Helpers/config.json "$PROJECT_DIR/Helpers/"
cp source_files/reports/reports.log "$PROJECT_DIR/reports/"

echo "✓ Directory structure created"
echo ""

# Prompt for threshold configuration
read -p "Do you want to update attendance thresholds? (y/n): " UPDATE_THRESHOLDS

if [ "$UPDATE_THRESHOLDS" = "y" ] || [ "$UPDATE_THRESHOLDS" = "Y" ]; then
    read -p "Enter Warning threshold (default 75): " WARNING_THRESHOLD
    read -p "Enter Failure threshold (default 50): " FAILURE_THRESHOLD
    
    # Use default values if empty
    WARNING_THRESHOLD=${WARNING_THRESHOLD:-75}
    FAILURE_THRESHOLD=${FAILURE_THRESHOLD:-50}
    
    # Update config.json using sed
    sed -i "s/\"warning\": [0-9]*/\"warning\": $WARNING_THRESHOLD/" "$PROJECT_DIR/Helpers/config.json"
    sed -i "s/\"failure\": [0-9]*/\"failure\": $FAILURE_THRESHOLD/" "$PROJECT_DIR/Helpers/config.json"
    
    echo "✓ Thresholds updated: Warning=$WARNING_THRESHOLD%, Failure=$FAILURE_THRESHOLD%"
fi

echo ""
echo "=== Environment Validation ==="

# Check for Python3
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✓ $PYTHON_VERSION is installed"
else
    echo "⚠️  WARNING: python3 is not installed on this system"
fi

# Verify directory structure
if [ -f "$PROJECT_DIR/attendance_checker.py" ] && \
   [ -f "$PROJECT_DIR/Helpers/assets.csv" ] && \
   [ -f "$PROJECT_DIR/Helpers/config.json" ] && \
   [ -d "$PROJECT_DIR/reports" ]; then
    echo "✓ Directory structure verified"
else
    echo "⚠️  WARNING: Directory structure incomplete"
fi

echo ""
echo "=== Setup Complete ==="
echo "Project created at: $PROJECT_DIR"
echo "To run: cd $PROJECT_DIR && python3 attendance_checker.py"
