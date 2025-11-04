# PyGit Global Installation Guide

## Method 1: Install as Python Package (Recommended)

### Create setup.py

First, create a `setup.py` file in the project root:

```python
from setuptools import setup, find_packages

setup(
    name='pygit',
    version='0.1.0',
    packages=find_packages(),
    entry_points={
        'console_scripts': [
            'pygit=pygit.__main__:main',
        ],
    },
    python_requires='>=3.6',
    author='PyGit Contributors',
    description='A Git implementation from scratch in Python',
    long_description=open('README.md').read(),
    long_description_content_type='text/markdown',
    classifiers=[
        'Development Status :: 3 - Alpha',
        'Intended Audience :: Developers',
        'Topic :: Software Development :: Version Control',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.6',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
    ],
)
```

### Install Globally

```bash
# From the project root directory
cd /home/dharshan/version-controll

# Install in development mode (recommended for testing)
pip install -e .

# Or install normally
pip install .

# Or install for current user only (no sudo needed)
pip install --user .
```

After installation, you can use `pygit` from anywhere:

```bash
cd ~/projects/myproject
pygit init
pygit add .
pygit commit -m "Initial commit"
```

---

## Method 2: Create Symlink to System PATH

```bash
# Make the script executable
chmod +x /home/dharshan/version-controll/pygit/__main__.py

# Create a wrapper script
sudo tee /usr/local/bin/pygit > /dev/null << 'EOF'
#!/usr/bin/env python3
import sys
import os

# Add PyGit to Python path
sys.path.insert(0, '/home/dharshan/version-controll')

# Run PyGit
from pygit.__main__ import main
sys.exit(main())
EOF

# Make it executable
sudo chmod +x /usr/local/bin/pygit
```

Now `pygit` works from anywhere:

```bash
cd ~/any/directory
pygit init
```

---

## Method 3: Add to PATH via Shell Configuration

### For Zsh (your shell):

```bash
# Add this to ~/.zshrc
echo 'export PATH="/home/dharshan/version-controll:$PATH"' >> ~/.zshrc
echo 'alias pygit="python3 -m pygit"' >> ~/.zshrc

# Reload shell configuration
source ~/.zshrc
```

### For Bash:

```bash
# Add this to ~/.bashrc
echo 'export PATH="/home/dharshan/version-controll:$PATH"' >> ~/.bashrc
echo 'alias pygit="python3 -m pygit"' >> ~/.bashrc

# Reload shell configuration
source ~/.bashrc
```

Now you can use:

```bash
cd ~/anywhere
pygit init
```

---

## Method 4: Create Standalone Executable Script

Create a standalone launcher script:

```bash
# Create the script
sudo tee /usr/local/bin/pygit > /dev/null << 'EOF'
#!/usr/bin/env python3
"""
PyGit - Global launcher script
"""
import sys
import os

# Add PyGit directory to Python path
PYGIT_DIR = '/home/dharshan/version-controll'
if PYGIT_DIR not in sys.path:
    sys.path.insert(0, PYGIT_DIR)

# Import and run
if __name__ == '__main__':
    from pygit.__main__ import main
    sys.exit(main())
EOF

# Make executable
sudo chmod +x /usr/local/bin/pygit
```

---

## Quick Setup Script (Automated)

Run this to set up global access automatically:

```bash
cd /home/dharshan/version-controll

# Create setup.py if it doesn't exist
cat > setup.py << 'EOF'
from setuptools import setup, find_packages

with open('README.md', 'r') as f:
    long_description = f.read()

setup(
    name='pygit',
    version='0.1.0',
    packages=find_packages(),
    entry_points={
        'console_scripts': [
            'pygit=pygit.__main__:main',
        ],
    },
    python_requires='>=3.6',
    author='PyGit Contributors',
    description='A Git implementation from scratch in Python',
    long_description=long_description,
    long_description_content_type='text/markdown',
)
EOF

# Install in development mode
pip install -e .

# Verify installation
which pygit
pygit --help
```

---

## Verification

After installation, test it from any directory:

```bash
# Go to home directory
cd ~

# Create test directory
mkdir pygit-test
cd pygit-test

# Use pygit
pygit init
echo "Test" > file.txt
pygit add file.txt
pygit commit -m "Test commit"
pygit log

# Cleanup
cd ..
rm -rf pygit-test
```

---

## Troubleshooting

### Command not found after pip install

```bash
# Check if pip's bin directory is in PATH
echo $PATH

# Add pip's user bin to PATH (add to ~/.zshrc)
export PATH="$HOME/.local/bin:$PATH"

# Reload shell
source ~/.zshrc
```

### Permission denied

```bash
# Use --user flag to install without sudo
pip install --user -e .

# Or use virtual environment
python3 -m venv ~/pygit-env
source ~/pygit-env/bin/activate
pip install -e /home/dharshan/version-controll
```

### Python module not found

```bash
# Make sure you're installing from the correct directory
cd /home/dharshan/version-controll
pwd  # Should show: /home/dharshan/version-controll

# Check PYTHONPATH
echo $PYTHONPATH

# Add to PYTHONPATH if needed (add to ~/.zshrc)
export PYTHONPATH="/home/dharshan/version-controll:$PYTHONPATH"
```

---

## Uninstallation

### If installed via pip:
```bash
pip uninstall pygit
```

### If using symlink:
```bash
sudo rm /usr/local/bin/pygit
```

### If using alias:
```bash
# Remove the alias and PATH lines from ~/.zshrc
nano ~/.zshrc
# Delete the lines, save, and reload
source ~/.zshrc
```

---

## Recommended: Development Mode Installation

For active development and testing:

```bash
cd /home/dharshan/version-controll
pip install -e .
```

This creates a symlink, so changes to the code take effect immediately without reinstalling!
