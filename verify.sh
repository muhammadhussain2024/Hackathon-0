#!/bin/bash
# Verification and smoke tests for AI Employee installation

set -e

echo "🔍 AI Employee Installation Verification"
echo "=========================================="
echo ""

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

PASS=0
FAIL=0

# Helper function to check file exists
check_file() {
    if [ -f "$1" ]; then
        echo -e "${GREEN}✓${NC} Found: $1"
        ((PASS++))
    else
        echo -e "${RED}✗${NC} Missing: $1"
        ((FAIL++))
    fi
}

# Helper function to check directory exists
check_dir() {
    if [ -d "$1" ]; then
        echo -e "${GREEN}✓${NC} Found: $1"
        ((PASS++))
    else
        echo -e "${RED}✗${NC} Missing: $1"
        ((FAIL++))
    fi
}

# 1. Check Python files
echo "📦 Python Modules"
check_file "ai_employee/__init__.py"
check_file "ai_employee/orchestrator.py"
check_file "ai_employee/watchdog.py"
check_file "ai_employee/watchers/base.py"
check_file "ai_employee/watchers/gmail.py"
check_file "ai_employee/watchers/whatsapp.py"
check_file "ai_employee/reasoning/claude_integration.py"
check_file "ai_employee/reasoning/planner.py"
check_file "ai_employee/actions/executor.py"
check_file "ai_employee/utils/config.py"
check_file "ai_employee/utils/validation.py"
echo ""

# 2. Check documentation
echo "📚 Documentation"
check_file "README.md"
check_file "QUICKSTART.md"
check_file "CONTRIBUTING.md"
check_file "ai_employee/docs/ARCHITECTURE.md"
check_file "ai_employee/docs/SECURITY.md"
check_file "ai_employee/docs/DEPLOYMENT.md"
echo ""

# 3. Check configuration
echo "⚙️  Configuration Files"
check_file ".env.example"
check_file "requirements.txt"
check_file "Dockerfile"
check_file "docker-compose.yml"
check_file "pytest.ini"
echo ""

# 4. Check systemd services
echo "🔧 Systemd Services"
check_file "systemd/ai-employee-orchestrator.service"
check_file "systemd/ai-employee-watchdog.service"
check_file "systemd/ai-employee-briefing.service"
check_file "systemd/ai-employee-briefing.timer"
echo ""

# 5. Check vault structure
echo "🗂️  Vault Structure"
check_dir "AI_Employee_Vault"
check_dir "AI_Employee_Vault/Needs_Action"
check_dir "AI_Employee_Vault/Plans"
check_dir "AI_Employee_Vault/Pending_Approval"
check_dir "AI_Employee_Vault/Approved"
check_dir "AI_Employee_Vault/Done"
check_dir "AI_Employee_Vault/Logs"
check_dir "AI_Employee_Vault/Briefings"
echo ""

# 6. Python validation (if python available)
echo "🐍 Python Environment"
if command -v python3 &> /dev/null; then
    echo -e "${GREEN}✓${NC} Python 3 found: $(python3 --version)"
    ((PASS++))
    
    # Check imports
    if python3 -c "import ai_employee; print('✓ ai_employee package imports')" 2>/dev/null; then
        ((PASS++))
    else
        echo -e "${YELLOW}⚠${NC}  ai_employee not importable (dependencies may not be installed)"
    fi
else
    echo -e "${RED}✗${NC} Python 3 not found"
    ((FAIL++))
fi
echo ""

# 7. Dependency check
echo "📦 Dependencies"
if [ -f "requirements.txt" ]; then
    echo "Required packages in requirements.txt:"
    cat requirements.txt | while read pkg; do
        if [ ! -z "$pkg" ]; then
            echo "  • $pkg"
        fi
    done
    ((PASS++))
fi
echo ""

# 8. Summary
echo "=========================================="
echo "📊 Verification Summary"
echo "=========================================="
TOTAL=$((PASS + FAIL))
echo -e "Checks passed: ${GREEN}${PASS}${NC}/${TOTAL}"
if [ $FAIL -gt 0 ]; then
    echo -e "Checks failed: ${RED}${FAIL}${NC}/${TOTAL}"
else
    echo -e "Checks failed: ${RED}0${NC}/${TOTAL}"
fi
echo ""

if [ $FAIL -eq 0 ]; then
    echo -e "${GREEN}✓ Installation verification PASSED${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Install dependencies:"
    echo "   pip install -r requirements.txt"
    echo ""
    echo "2. Configure environment:"
    echo "   cp .env.example .env"
    echo "   nano .env  # Add CLAUDE_API_KEY"
    echo ""
    echo "3. Test the system:"
    echo "   DRY_RUN=true python -m ai_employee.orchestrator"
    echo ""
    echo "4. Run tests:"
    echo "   pytest ai_employee/tests/ -v"
    echo ""
    echo "5. Start services:"
    echo "   systemctl --user start ai-employee-watchdog"
    echo ""
else
    echo -e "${RED}✗ Installation verification FAILED${NC}"
    echo "Please resolve the missing files/directories above"
    exit 1
fi
