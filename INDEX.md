# PyGit - Documentation Index

Welcome to PyGit, a complete Git implementation built from scratch in Python!

## 📚 Documentation

### Getting Started
0. **[INSTALL.md](INSTALL.md)** - Install PyGit globally! ⭐
   - System-wide installation guide
   - Multiple installation methods
   - Quick setup scripts
   - Troubleshooting

1. **[README.md](README.md)** - Start here!
   - Project overview
   - What PyGit is and why it exists
   - Quick start guide
   - Project structure
   - Learning resources

### User Guides
2. **[USAGE.md](USAGE.md)** - Complete user guide
   - Command reference
   - Workflow examples
   - Understanding Git internals
   - Tips and tricks
   - Troubleshooting

3. **[QUICKREF.md](QUICKREF.md)** - Quick reference
   - Command cheat sheet
   - Object formats
   - Common patterns
   - Python API examples

### Technical Documentation
4. **[ARCHITECTURE.md](ARCHITECTURE.md)** - Deep dive into design
   - Core components explained
   - Data structures
   - Algorithms
   - Implementation notes
   - Exercises for learners

5. **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - What's been built
   - Complete feature list
   - Architecture overview
   - Testing results
   - Future roadmap
   - Key takeaways

## 🧪 Code Examples

### Basic Testing
- **[test_pygit.py](test_pygit.py)** - Comprehensive test suite
  - Plumbing command tests
  - Full workflow tests
  - Verification tests

### Advanced Examples
- **[examples_advanced.py](examples_advanced.py)** - Internal API demonstrations
  - Manual object creation
  - Index manipulation
  - Commit history building
  - Content deduplication
  - Raw object inspection

## 🗂️ Source Code

### Package Structure
```
pygit/
├── __init__.py           # Package initialization
├── __main__.py          # CLI entry point
├── objects/             # Object database
│   ├── base.py         # Core read/write operations
│   ├── blob.py         # Blob objects
│   ├── tree.py         # Tree objects (directories)
│   └── commit.py       # Commit objects
├── index/              # Staging area
│   └── index.py        # Binary index format
├── refs/               # References
│   └── refs.py         # Branches, tags, HEAD
├── commands/           # CLI commands
│   ├── init.py         # Initialize repository
│   ├── hash_object.py  # Create blobs (plumbing)
│   ├── cat_file.py     # Inspect objects (plumbing)
│   ├── add.py          # Stage files
│   ├── commit.py       # Create commits
│   ├── status.py       # Show status
│   └── log.py          # View history
└── utils/              # Utilities
    └── hash.py         # SHA-1 and compression
```

## 🚀 Quick Start

### 1. Run Tests
```bash
python test_pygit.py
```

### 2. Try Basic Commands
```bash
python -m pygit init
echo "Hello" > file.txt
python -m pygit add file.txt
python -m pygit commit -m "First commit"
python -m pygit log
```

### 3. Explore Advanced Examples
```bash
python examples_advanced.py
```

## 📖 Learning Path

### For Beginners
1. Read **README.md** for overview
2. Run **test_pygit.py** to see it work
3. Read **USAGE.md** for commands
4. Try the examples in USAGE.md
5. Use **QUICKREF.md** as reference

### For Advanced Users
1. Read **ARCHITECTURE.md** for design
2. Study the source code in `pygit/`
3. Run **examples_advanced.py**
4. Experiment with the Python API
5. Read **PROJECT_SUMMARY.md** for roadmap

### For Contributors
1. Understand the architecture
2. Review test coverage in test_pygit.py
3. Check PROJECT_SUMMARY.md for TODOs
4. Pick a feature to implement
5. Follow the existing code style

## 🎯 What You'll Learn

### Computer Science Concepts
- **Content-addressable storage** - Using hashes as keys
- **Merkle trees** - Cryptographic verification
- **Directed Acyclic Graphs** - History representation
- **Binary file formats** - Efficient data storage
- **Data compression** - zlib usage
- **Immutable data structures** - Write-once semantics

### Software Engineering
- **Layered architecture** - Separation of concerns
- **Command pattern** - CLI design
- **Binary protocols** - Low-level data manipulation
- **Testing strategies** - Unit and integration tests
- **API design** - Plumbing vs porcelain

### Git Internals
- How objects are stored (blobs, trees, commits)
- How the index works (staging area)
- How references work (branches, tags)
- How commits form a DAG
- How Git achieves speed and efficiency

## 🔍 Key Files to Study

### Core Algorithms
1. **pygit/utils/hash.py** - Object hashing and compression
2. **pygit/objects/base.py** - Object read/write
3. **pygit/index/index.py** - Binary index format
4. **pygit/commands/commit.py** - Tree building algorithm

### Data Structures
1. **pygit/objects/tree.py** - Binary tree format
2. **pygit/objects/commit.py** - Commit format
3. **pygit/index/index.py** - Index entry structure

### Workflows
1. **pygit/commands/add.py** - Staging process
2. **pygit/commands/commit.py** - Commit creation
3. **pygit/commands/status.py** - Three-tree comparison

## 📊 Features Implemented

### ✅ Complete
- Content-addressable object database
- Blob, tree, and commit objects
- Binary index (staging area)
- References (branches, tags, HEAD)
- Commands: init, add, commit, status, log
- Object compression with zlib
- SHA-1 based deduplication
- Merkle DAG structure

### ⏳ Future Work
- 3-way merge algorithm
- Merge conflict resolution
- Branch switching (checkout)
- Packfile format
- Network protocols (fetch, push, clone)
- Annotated tags
- Git hooks

## 🛠️ Development

### Requirements
- Python 3.6+
- No external dependencies!

### Testing
```bash
# Run all tests
python test_pygit.py

# Run advanced examples
python examples_advanced.py

# Test specific command
python -m pygit init test_repo
cd test_repo
echo "test" > file.txt
python -m pygit add file.txt
python -m pygit commit -m "test"
python -m pygit log
```

### Debugging
```bash
# View raw objects
python3 -c "
import zlib
with open('.git/objects/XX/YY...', 'rb') as f:
    print(zlib.decompress(f.read()))
"

# Inspect index
python3 -c "
from pygit.index.index import read_index
index = read_index('.')
for e in index.entries:
    print(f'{e.path}: {e.sha}')
"
```

## 📚 Additional Resources

### Official Git Documentation
- [Git Internals](https://git-scm.com/book/en/v2/Git-Internals-Plumbing-and-Porcelain)
- [Git Objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects)
- [Index Format](https://git-scm.com/docs/index-format)
- [Pack Format](https://git-scm.com/docs/pack-format)

### Learning Resources
- [Write Yourself a Git (wyag)](https://wyag.thb.lt/)
- [CodeCrafters Git Challenge](https://app.codecrafters.io/courses/git)
- [Git from the Bottom Up](https://jwiegley.github.io/git-from-the-bottom-up/)

### Reference Implementations
- [go-git](https://github.com/go-git/go-git) - Pure Go
- [libgit2](https://libgit2.org/) - Portable C
- [ugit](https://github.com/joeshang/ugit) - Python

## 🤝 Contributing

This is an educational project. Feel free to:
- Experiment with the code
- Add new features
- Fix bugs
- Improve documentation
- Share your learning

## 📝 License

MIT License - See the project for details.

## 🎓 Educational Use

Perfect for:
- Learning Git internals
- Understanding content-addressable systems
- Studying binary file formats
- Teaching version control concepts
- Computer science coursework

## ⚡ Quick Navigation

| Topic | Document |
|-------|----------|
| Overview | [README.md](README.md) |
| User Guide | [USAGE.md](USAGE.md) |
| Architecture | [ARCHITECTURE.md](ARCHITECTURE.md) |
| Quick Ref | [QUICKREF.md](QUICKREF.md) |
| Summary | [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) |
| Tests | [test_pygit.py](test_pygit.py) |
| Examples | [examples_advanced.py](examples_advanced.py) |

---

**Happy Learning! 🚀**

Start with [README.md](README.md) and explore from there!
