#!/bin/bash

# Wissen Seating Management System - Startup Script

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=================================${NC}"
echo -e "${GREEN}Wissen Seating Management System${NC}"
echo -e "${GREEN}=================================${NC}\n"

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python 3 is not installed${NC}"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo -e "${GREEN}✓ Python 3 found${NC}"
python3 --version

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "\n${YELLOW}Creating virtual environment...${NC}"
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo -e "${RED}✗ Failed to create virtual environment${NC}"
        exit 1
    fi
    echo -e "${GREEN}✓ Virtual environment created${NC}"
fi

# Activate virtual environment
echo -e "\n${YELLOW}Activating virtual environment...${NC}"
source venv/bin/activate

# Install requirements
echo -e "\n${YELLOW}Installing dependencies...${NC}"
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo -e "${RED}✗ Failed to install dependencies${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Dependencies installed${NC}"

# Initialize database
if [ ! -f "instance/seating.db" ]; then
    echo -e "\n${YELLOW}Initializing database...${NC}"
    python3 init_db.py
    if [ $? -ne 0 ]; then
        echo -e "${RED}✗ Failed to initialize database${NC}"
        exit 1
    fi
    echo -e "${GREEN}✓ Database initialized${NC}"
fi

# Start the application
echo -e "\n${GREEN}=================================${NC}"
echo -e "${GREEN}Starting Flask Application${NC}"
echo -e "${GREEN}=================================${NC}"
echo -e "${YELLOW}Access the application at: http://localhost:5000${NC}"
echo -e "${YELLOW}Press Ctrl+C to stop the server${NC}\n"

python3 run.py
