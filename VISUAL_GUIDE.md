# PyGit Visual Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                         PyGit Architecture                          │
└─────────────────────────────────────────────────────────────────────┘

                    User Commands (Porcelain)
                            ▼
        ┌──────────┬──────────┬──────────┬──────────┐
        │   init   │   add    │  commit  │   log    │
        └──────────┴──────────┴──────────┴──────────┘
                            ▼
                  Plumbing Commands
                            ▼
        ┌──────────┬──────────┬──────────┬──────────┐
        │  hash-   │  cat-    │  write-  │ commit-  │
        │  object  │  file    │  tree    │  tree    │
        └──────────┴──────────┴──────────┴──────────┘
                            ▼
        ┌───────────────────────────────────────────┐
        │              Core Components              │
        │                                           │
        │  ┌─────────────┐  ┌──────────────────┐  │
        │  │   Objects   │  │      Index       │  │
        │  │  Database   │  │  (Staging Area)  │  │
        │  └─────────────┘  └──────────────────┘  │
        │                                           │
        │  ┌─────────────┐  ┌──────────────────┐  │
        │  │ References  │  │     Utilities    │  │
        │  │ (Branches)  │  │  (Hash, Compress)│  │
        │  └─────────────┘  └──────────────────┘  │
        └───────────────────────────────────────────┘
                            ▼
        ┌───────────────────────────────────────────┐
        │          Filesystem (.git/)               │
        │                                           │
        │  objects/  refs/  HEAD  index  config    │
        └───────────────────────────────────────────┘
```

## Object Database Structure

```
Content-Addressable Key-Value Store
────────────────────────────────────

Input:  "Hello, World!"
   ↓
Header: "blob 14\0"
   ↓
Full:   "blob 14\0Hello, World!"
   ↓
SHA-1:  8ab686eafeb1f44702738c8b0f24f2567c36da6d
   ↓
Store:  .git/objects/8a/b686eafeb1f44702738c8b0f24f2567c36da6d
        (zlib compressed)


Object Types
────────────

┌─────────────────────────────────────────────────────────┐
│                        Blob                              │
│  ┌────────────────────────────────────────────────┐     │
│  │ Header: blob [size]\0                          │     │
│  │ Content: [raw file bytes]                      │     │
│  └────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                        Tree                              │
│  ┌────────────────────────────────────────────────┐     │
│  │ Entry 1: [mode] [name]\0[20-byte SHA-1]       │     │
│  │ Entry 2: [mode] [name]\0[20-byte SHA-1]       │     │
│  │ Entry 3: [mode] [name]\0[20-byte SHA-1]       │     │
│  └────────────────────────────────────────────────┘     │
│  Binary format, sorted by name                          │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                      Commit                              │
│  ┌────────────────────────────────────────────────┐     │
│  │ tree [sha]                                     │     │
│  │ parent [sha]                                   │     │
│  │ author [name] <[email]> [time] [tz]           │     │
│  │ committer [name] <[email]> [time] [tz]        │     │
│  │                                                │     │
│  │ [commit message]                               │     │
│  └────────────────────────────────────────────────┘     │
│  ASCII format                                            │
└─────────────────────────────────────────────────────────┘
```

## Merkle DAG Example

```
Commit Graph (History)
──────────────────────

    Commit C (526b7c3...)
    │
    ├─ tree: 69a3db7...
    │  └─ 100644 version.txt → blob 96cbc46... ("Version 3")
    │
    └─ parent: Commit B (6053f09...)
       │
       ├─ tree: b966c89...
       │  └─ 100644 version.txt → blob ed3918a... ("Version 2")
       │
       └─ parent: Commit A (96410b4...)
          │
          ├─ tree: 831c6e7...
          │  └─ 100644 version.txt → blob 6cc8a4a... ("Version 1")
          │
          └─ parent: (none - root commit)


Properties:
───────────
✓ Changing version.txt changes its blob hash
✓ Changing blob hash changes tree hash
✓ Changing tree hash changes commit hash
✓ All subsequent commits also change
✓ History is cryptographically verifiable
```

## Three-Tree Architecture

```
Git's Three Trees
─────────────────

┌─────────────────────────────────────────────────────────┐
│                  Working Directory                       │
│  ┌──────────────────────────────────────────────┐       │
│  │  file1.txt    file2.txt    directory/        │       │
│  │  (Actual files on disk)                      │       │
│  └──────────────────────────────────────────────┘       │
└─────────────────────────────────────────────────────────┘
                        │
                  git add │
                        ▼
┌─────────────────────────────────────────────────────────┐
│                  Index (.git/index)                      │
│  ┌──────────────────────────────────────────────┐       │
│  │  file1.txt → blob abc123... (+ metadata)     │       │
│  │  file2.txt → blob def456... (+ metadata)     │       │
│  │  directory/file3.txt → blob 789ghi...        │       │
│  └──────────────────────────────────────────────┘       │
│  Binary format, sorted by path                          │
└─────────────────────────────────────────────────────────┘
                        │
                git commit │
                        ▼
┌─────────────────────────────────────────────────────────┐
│              HEAD Commit (Repository)                    │
│  ┌──────────────────────────────────────────────┐       │
│  │  Commit: xyz789...                           │       │
│  │  ├─ tree: root123...                         │       │
│  │  │  ├─ 100644 file1.txt → blob abc123...    │       │
│  │  │  ├─ 100644 file2.txt → blob def456...    │       │
│  │  │  └─ 040000 directory → tree sub456...    │       │
│  │  │     └─ 100644 file3.txt → blob 789ghi... │       │
│  │  └─ parent: (previous commit)                │       │
│  └──────────────────────────────────────────────┘       │
│  Immutable history                                       │
└─────────────────────────────────────────────────────────┘


Commands:
─────────
Working Dir → Index:     git add
Index → Repository:      git commit
Repository → Working:    git checkout
Working ↔ Index ↔ HEAD:  git status
```

## Index Binary Format

```
.git/index File Structure
─────────────────────────

┌────────────────────────────────────────────────────┐
│                    Header (12 bytes)                │
├────────────────────────────────────────────────────┤
│  'DIRC' signature (4 bytes)                        │
│  Version: 2 (4 bytes, big-endian)                  │
│  Entry count: N (4 bytes, big-endian)              │
└────────────────────────────────────────────────────┘
                        │
                        ▼
┌────────────────────────────────────────────────────┐
│              Entry 1 (62+ bytes)                    │
├────────────────────────────────────────────────────┤
│  ctime_s, ctime_n (8 bytes)                        │
│  mtime_s, mtime_n (8 bytes)                        │
│  dev, ino (8 bytes)                                │
│  mode, uid, gid (12 bytes)                         │
│  size (4 bytes)                                    │
│  SHA-1 hash (20 bytes)                             │
│  flags (2 bytes) [stage | path_length]            │
│  path (null-terminated, variable)                  │
│  padding (to 8-byte boundary)                      │
└────────────────────────────────────────────────────┘
                        │
                        ▼
                    Entry 2...
                    Entry N...
                        │
                        ▼
┌────────────────────────────────────────────────────┐
│             Checksum (20 bytes)                     │
├────────────────────────────────────────────────────┤
│  SHA-1 of entire file (excluding checksum)         │
└────────────────────────────────────────────────────┘

Total size: 12 + (N * ~70) + 20 bytes
(varies based on path lengths)
```

## Command Flow: git add

```
git add file.txt
────────────────

1. Read file.txt from working directory
   ↓
2. Calculate SHA-1 of "blob [size]\0[content]"
   ↓
3. Compress with zlib
   ↓
4. Write to .git/objects/XX/YYYY...
   ↓
5. Get file metadata (mtime, size, etc.)
   ↓
6. Read current .git/index
   ↓
7. Update or add entry:
   - path: "file.txt"
   - SHA-1: (from step 2)
   - metadata: (from step 5)
   ↓
8. Write updated .git/index


Result:
───────
✓ Blob created in object database
✓ Index updated with file info
✓ Ready for commit
```

## Command Flow: git commit

```
git commit -m "message"
───────────────────────

1. Read .git/index
   ↓
2. Group entries by directory:
   {
     '': ['file1.txt', 'file2.txt'],
     'src': ['main.py'],
     'src/lib': ['helper.py']
   }
   ↓
3. Build trees bottom-up:
   - Create tree for 'src/lib' → hash A
   - Create tree for 'src' → hash B (includes A)
   - Create tree for '' (root) → hash C (includes B)
   ↓
4. Get parent commit from HEAD
   ↓
5. Create commit object:
   tree C
   parent (HEAD)
   author info
   message
   ↓
6. Write commit to .git/objects/
   ↓
7. Update HEAD reference:
   .git/refs/heads/master → new commit hash


Result:
───────
✓ Tree objects created
✓ Commit object created
✓ HEAD updated
✓ Snapshot saved
```

## Reference System

```
.git Directory Structure
────────────────────────

.git/
├── objects/
│   ├── 8a/
│   │   └── b686eafeb1f44702738c8b0f24f2567c36da6d
│   ├── 96/
│   │   └── 410b467056ea4ce8ac88c38f2e97b26badfb17
│   └── ...
│
├── refs/
│   ├── heads/
│   │   ├── master          → "526b7c36b4..."
│   │   └── feature-branch  → "6053f09507..."
│   └── tags/
│       └── v1.0            → "96410b4670..."
│
├── HEAD                     → "ref: refs/heads/master"
├── index                    → (binary file)
└── config                   → (text file)


HEAD States:
────────────

Symbolic (on branch):
HEAD → "ref: refs/heads/master"
  └─→ refs/heads/master → "526b7c36b4..."

Detached (direct commit):
HEAD → "526b7c36b4..."
```

## Data Flow Summary

```
Complete Workflow
─────────────────

1. CREATE FILE
   ↓
   file.txt
   
2. ADD (Stage)
   ↓
   hash-object -w → .git/objects/XX/YY
   update → .git/index
   
3. COMMIT (Snapshot)
   ↓
   write-tree → .git/objects/AA/BB (trees)
   commit-tree → .git/objects/CC/DD (commit)
   update → .git/refs/heads/master
   
4. VIEW (History)
   ↓
   read .git/refs/heads/master
   ↓
   read commit objects
   ↓
   display history


Key Properties:
───────────────
✓ Objects are immutable
✓ References are mutable pointers
✓ Content-addressable (SHA-1 keys)
✓ Automatic deduplication
✓ Cryptographic verification
```

## Performance Characteristics

```
Operation Complexity
────────────────────

Object Creation:     O(n) where n = file size
Object Lookup:       O(1) hash lookup
Index Read:          O(m) where m = entries
Index Write:         O(m log m) for sorting
Tree Build:          O(m) from index
Commit Create:       O(1) write operation
Status Check:        O(m) index scan
Log Display:         O(k) where k = commits shown


Space Efficiency:
─────────────────
✓ Deduplication: Same content stored once
✓ Compression: zlib on all objects
✓ Packfiles: Delta compression (future)


Time Efficiency:
────────────────
✓ Status: Metadata check before hashing
✓ Commit: Tree building from sorted index
✓ References: Simple file read/write
```

---

This visual guide shows how all components work together to form
a complete content-addressable version control system!
