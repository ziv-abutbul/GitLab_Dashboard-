#!/bin/bash

# GitLab Dashboard - Endpoint Testing Script
# Tests all Step 1 endpoints

BASE_URL="http://localhost:5000"
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "======================================"
echo "GitLab Dashboard - Endpoint Tests"
echo "======================================"
echo

# Function to test endpoint
test_endpoint() {
    local name=$1
    local url=$2
    
    echo -e "${YELLOW}Testing:${NC} $name"
    echo "URL: $url"
    
    response=$(curl -s -w "\n%{http_code}" "$url")
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | sed '$d')
    
    if [ "$http_code" -eq 200 ] || [ "$http_code" -eq 503 ]; then
        echo -e "${GREEN}✓ Status: $http_code${NC}"
        echo "$body" | python3 -m json.tool 2>/dev/null || echo "$body"
    else
        echo -e "${RED}✗ Status: $http_code${NC}"
        echo "$body"
    fi
    
    echo
    echo "--------------------------------------"
    echo
}

# Test endpoints
test_endpoint "1. Health Check" "$BASE_URL/health"
test_endpoint "2. Ping" "$BASE_URL/ping"
test_endpoint "3. Readiness Check" "$BASE_URL/ready"
test_endpoint "4. Configuration" "$BASE_URL/api/v1/config"
test_endpoint "5. GitLab Connection Test" "$BASE_URL/api/v1/gitlab/test"
test_endpoint "6. Metrics Overview (7d)" "$BASE_URL/api/v1/metrics/overview?period=7d"
test_endpoint "7. Metrics Overview (24h)" "$BASE_URL/api/v1/metrics/overview?period=24h"
test_endpoint "8. Metrics Overview (30d)" "$BASE_URL/api/v1/metrics/overview?period=30d"

echo "======================================"
echo "All tests completed!"
echo "======================================"
