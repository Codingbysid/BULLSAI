#!/bin/bash

# Comprehensive Test Runner for AI Trading Platform
# Runs all unit, integration, and E2E tests

echo "🧪 Starting Comprehensive Test Suite for AI Trading Platform"
echo "=========================================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if we're in the right directory
if [ ! -f "requirements.txt" ]; then
    print_error "Please run this script from the project root directory"
    exit 1
fi

# Check if virtual environment is activated
if [[ "$VIRTUAL_ENV" == "" ]]; then
    print_warning "Virtual environment not detected. Consider activating one."
fi

# Install test dependencies if needed
print_status "Checking test dependencies..."
pip install pytest requests pandas numpy flask flask-cors > /dev/null 2>&1

# Create test results directory
mkdir -p test_results

# Start timing
START_TIME=$(date +%s)

# Run Unit Tests
print_status "Running Unit Tests..."
python -m pytest tests/unit/ -v --tb=short --junitxml=test_results/unit_tests.xml
UNIT_EXIT_CODE=$?

if [ $UNIT_EXIT_CODE -eq 0 ]; then
    print_success "Unit tests completed successfully"
else
    print_error "Unit tests failed"
fi

# Run Integration Tests
print_status "Running Integration Tests..."
python -m pytest tests/integration/ -v --tb=short --junitxml=test_results/integration_tests.xml
INTEGRATION_EXIT_CODE=$?

if [ $INTEGRATION_EXIT_CODE -eq 0 ]; then
    print_success "Integration tests completed successfully"
else
    print_error "Integration tests failed"
fi

# Check if backend service is available for E2E tests
print_status "Checking backend service availability..."
if curl -s http://localhost:5001/api/health > /dev/null 2>&1; then
    print_success "Backend service is available"
    
    # Run E2E Tests
    print_status "Running E2E Tests..."
    python tests/e2e/run_e2e_tests.py
    E2E_EXIT_CODE=$?
    
    if [ $E2E_EXIT_CODE -eq 0 ]; then
        print_success "E2E tests completed successfully"
    else
        print_error "E2E tests failed"
    fi
else
    print_warning "Backend service not available. Skipping E2E tests."
    print_status "To run E2E tests, start the backend service:"
    echo "  cd trading-platform/backend"
    echo "  python simple_app.py"
    E2E_EXIT_CODE=0  # Don't fail the build if E2E tests are skipped
fi

# Calculate total time
END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))

# Generate test summary
print_status "Generating test summary..."

# Count test results
UNIT_TESTS=$(find test_results -name "unit_tests.xml" -exec grep -c "testcase" {} \; 2>/dev/null || echo "0")
INTEGRATION_TESTS=$(find test_results -name "integration_tests.xml" -exec grep -c "testcase" {} \; 2>/dev/null || echo "0")

# Check for E2E test results
if [ -f "e2e_test_report_*.json" ]; then
    E2E_REPORT=$(ls e2e_test_report_*.json | tail -1)
    if [ -n "$E2E_REPORT" ]; then
        E2E_SUMMARY=$(python -c "
import json
import sys
try:
    with open('$E2E_REPORT', 'r') as f:
        data = json.load(f)
    summary = data.get('summary', {})
    print(f\"E2E Test Suites: {summary.get('total_test_suites', 0)}\")
    print(f\"E2E Passed: {summary.get('passed_test_suites', 0)}\")
    print(f\"E2E Failed: {summary.get('failed_test_suites', 0)}\")
    print(f\"E2E Success Rate: {summary.get('success_rate', 0):.2%}\")
except Exception as e:
    print('E2E Summary: Not available')
" 2>/dev/null)
    else
        E2E_SUMMARY="E2E Summary: Not available"
    fi
else
    E2E_SUMMARY="E2E Summary: Skipped (backend not available)"
fi

# Print final summary
echo ""
echo "=========================================================="
echo "🎯 TEST SUMMARY"
echo "=========================================================="
echo "⏱️  Total Duration: ${DURATION}s"
echo ""
echo "📊 Test Results:"
echo "  Unit Tests: $UNIT_TESTS test cases"
echo "  Integration Tests: $INTEGRATION_TESTS test cases"
echo "  $E2E_SUMMARY"
echo ""

# Determine overall success
if [ $UNIT_EXIT_CODE -eq 0 ] && [ $INTEGRATION_EXIT_CODE -eq 0 ] && [ $E2E_EXIT_CODE -eq 0 ]; then
    print_success "🎉 All tests passed!"
    OVERALL_EXIT_CODE=0
else
    print_error "❌ Some tests failed"
    OVERALL_EXIT_CODE=1
fi

echo ""
echo "📁 Test reports saved to:"
echo "  - test_results/unit_tests.xml"
echo "  - test_results/integration_tests.xml"
if [ -f "e2e_test_report_*.json" ]; then
    echo "  - e2e_test_report_*.json"
fi

echo ""
echo "🚀 Next Steps:"
echo "  - Review test results for any failures"
echo "  - Fix any failing tests"
echo "  - Run specific test suites if needed:"
echo "    python -m pytest tests/unit/ -v"
echo "    python -m pytest tests/integration/ -v"
echo "    python tests/e2e/run_e2e_tests.py"

exit $OVERALL_EXIT_CODE 