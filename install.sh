#!/bin/bash
# Quick installation script for PyGit global access

echo "PyGit Global Installation Script"
echo "================================="
echo ""

PYGIT_DIR="/home/dharshan/version-controll"
INSTALL_PATH="/usr/local/bin/pygit"

# Check if PyGit directory exists
if [ ! -d "$PYGIT_DIR" ]; then
    echo "Error: PyGit directory not found at $PYGIT_DIR"
    exit 1
fi

# Create wrapper script
echo "Creating global pygit command..."
cat > /tmp/pygit_wrapper << 'EOF'
#!/usr/bin/env python3
import sys
sys.path.insert(0, '/home/dharshan/version-controll')
from pygit.__main__ import main
sys.exit(main())
EOF

# Make executable
chmod +x /tmp/pygit_wrapper

# Install to system
echo "Installing to $INSTALL_PATH..."
sudo cp /tmp/pygit_wrapper "$INSTALL_PATH"

# Verify
if command -v pygit &> /dev/null; then
    echo ""
    echo "✓ Installation successful!"
    echo ""
    echo "You can now use 'pygit' from anywhere:"
    echo "  pygit init"
    echo "  pygit add <files>"
    echo "  pygit commit -m 'message'"
    echo "  pygit log"
    echo ""
    pygit --help
else
    echo "✗ Installation failed"
    exit 1
fi

# Cleanup
rm /tmp/pygit_wrapper
