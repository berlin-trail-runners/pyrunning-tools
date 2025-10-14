# Local Development Guide

## Setup for Local Development

### 1. Install Package in Development Mode
```bash
cd pyrunning_tools
pip install -e .
```

This installs the package in "editable" mode - changes to code are immediately available without reinstalling.

### 2. Testing Directory Structure
```
../testing_playground/          # Outside git scope
├── test_runner.py             # Main test script
├── sample_routes/             # Sample GPX files
│   ├── 10k_route.gpx
│   ├── marathon_route.gpx
│   └── ultra_100k_route.gpx
├── test_outputs/              # Generated outputs
└── scenarios/                 # Different test scenarios
```

### 3. Development Workflow

1. **Make code changes** in `berlin_trail_runners/`
2. **Test immediately** using the testing playground
3. **No reinstall needed** due to editable install
4. **Keep test files separate** from git repository

### 4. Quick Test Commands
```bash
# Install dependencies
pip install -r requirements.txt

# Install package in dev mode
pip install -e .

# Run tests (from testing playground)
cd ../testing_playground
python test_runner.py
```

### 5. Package Structure for Development
```
pyrunning_tools/                    # Main package (in git)
├── berlin_trail_runners/
│   ├── __init__.py
│   └── pace_strategy.py
├── setup.py
├── requirements.txt
└── README.md

../testing_playground/             # Testing area (outside git)
├── test_runner.py
├── sample_routes/
└── test_outputs/
```

### 6. Git Ignore Recommendations
Add to `.gitignore`:
```
# Testing and development
../testing_playground/
*.pyc
__pycache__/
build/
dist/
*.egg-info/
.pytest_cache/
```