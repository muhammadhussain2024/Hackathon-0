#!/bin/bash
set -e

echo "🚀 Setting up AI Employee..."

# Check Python version
python_version=$(python3 --version | cut -d' ' -f2)
echo "✓ Python version: $python_version"

# Install dependencies
echo "📦 Installing dependencies..."
pip install -q -r requirements.txt

# Create vault directories
echo "📁 Creating vault structure..."
mkdir -p AI_Employee_Vault/{Inbox,Needs_Action,Plans,Pending_Approval,Approved,Rejected,Done,Logs,Briefings,Accounting}

# Initialize .env if not present
if [ ! -f .env ]; then
    echo "⚙️  Creating .env from template..."
    cp .env.example .env
    echo "⚠️  IMPORTANT: Edit .env with your API keys and credentials"
else
    echo "✓ .env already exists"
fi

# Install systemd services (optional)
read -p "Install systemd services? (y/N) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "📦 Installing systemd services..."
    mkdir -p ~/.config/systemd/user
    cp systemd/*.service ~/.config/systemd/user/
    systemctl --user daemon-reload
    echo "✓ Services installed. Run 'systemctl --user start ai-employee-watchdog' to start"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env with your credentials"
echo "2. Run: python -m ai_employee.orchestrator"
echo "3. Or start services: systemctl --user start ai-employee-watchdog"
