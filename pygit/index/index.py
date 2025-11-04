"""
Index (staging area) operations.

The index is the bridge between the working directory and the repository.
It's stored as a binary file at .git/index and contains:
- File metadata (timestamps, sizes, permissions)
- SHA-1 hashes of staged content
- Staging information (for merge conflicts)
"""

import os
import struct
import stat
from typing import List, Optional
from dataclasses import dataclass


@dataclass
class IndexEntry:
    """
    Represents a single entry in the Git index.
    
    This is the cached state of a file, including both its content hash
    and filesystem metadata for efficient status checks.
    """
    # Timestamps (seconds, nanoseconds)
    ctime_s: int
    ctime_n: int
    mtime_s: int
    mtime_n: int
    
    # Device and inode
    dev: int
    ino: int
    
    # Mode and permissions
    mode: int
    
    # User and group
    uid: int
    gid: int
    
    # File size
    size: int
    
    # Content hash
    sha: str
    
    # Flags (includes stage for merge conflicts)
    flags: int
    
    # Path
    path: str
    
    @property
    def stage(self) -> int:
        """Get the stage number (0=normal, 1=base, 2=ours, 3=theirs)."""
        return (self.flags >> 12) & 0x3
    
    def __lt__(self, other):
        """Comparison for sorting entries by path."""
        return self.path < other.path


class Index:
    """
    Represents the Git index (.git/index file).
    
    Format:
        Header (12 bytes):
            - Signature: b'DIRC' (4 bytes)
            - Version: 2, 3, or 4 (4 bytes, big-endian)
            - Entry count (4 bytes, big-endian)
        
        Entries (variable):
            - N sorted index entries
        
        Extensions (optional):
            - Tree cache, resolve undo, etc.
        
        Checksum (20 bytes):
            - SHA-1 of entire index file
    """
    
    SIGNATURE = b'DIRC'
    VERSION = 2
    
    def __init__(self):
        self.entries: List[IndexEntry] = []
        self.version = self.VERSION
    
    def add_entry(self, entry: IndexEntry):
        """
        Add or update an entry in the index.
        
        Args:
            entry: IndexEntry to add
        """
        # Remove existing entry with same path and stage
        self.entries = [
            e for e in self.entries
            if not (e.path == entry.path and e.stage == entry.stage)
        ]
        
        # Add new entry
        self.entries.append(entry)
        
        # Keep sorted
        self.entries.sort()
    
    def get_entry(self, path: str, stage: int = 0) -> Optional[IndexEntry]:
        """
        Get an entry by path and stage.
        
        Args:
            path: File path
            stage: Stage number (0=normal)
            
        Returns:
            IndexEntry or None if not found
        """
        for entry in self.entries:
            if entry.path == path and entry.stage == stage:
                return entry
        return None
    
    def remove_entry(self, path: str, stage: Optional[int] = None):
        """
        Remove entry(ies) by path.
        
        Args:
            path: File path
            stage: If specified, only remove that stage. Otherwise remove all stages.
        """
        if stage is not None:
            self.entries = [
                e for e in self.entries
                if not (e.path == path and e.stage == stage)
            ]
        else:
            self.entries = [e for e in self.entries if e.path != path]
    
    def to_bytes(self) -> bytes:
        """
        Serialize index to binary format.
        
        Returns:
            Complete index file content with checksum
        """
        import hashlib
        
        data = b''
        
        # Header
        data += self.SIGNATURE
        data += struct.pack('>I', self.version)
        data += struct.pack('>I', len(self.entries))
        
        # Entries
        for entry in self.entries:
            entry_data = self._encode_entry(entry)
            data += entry_data
        
        # Calculate checksum
        checksum = hashlib.sha1(data).digest()
        data += checksum
        
        return data
    
    def _encode_entry(self, entry: IndexEntry) -> bytes:
        """
        Encode a single index entry to binary format.
        
        Format (62+ bytes):
            - ctime: 8 bytes (4s + 4ns)
            - mtime: 8 bytes (4s + 4ns)
            - dev: 4 bytes
            - ino: 4 bytes
            - mode: 4 bytes
            - uid: 4 bytes
            - gid: 4 bytes
            - size: 4 bytes
            - sha: 20 bytes
            - flags: 2 bytes
            - path: variable, null-terminated
            - padding: to 8-byte boundary
        """
        data = b''
        
        # Timestamps
        data += struct.pack('>II', entry.ctime_s, entry.ctime_n)
        data += struct.pack('>II', entry.mtime_s, entry.mtime_n)
        
        # Device and inode
        data += struct.pack('>I', entry.dev)
        data += struct.pack('>I', entry.ino)
        
        # Mode
        data += struct.pack('>I', entry.mode)
        
        # User and group
        data += struct.pack('>I', entry.uid)
        data += struct.pack('>I', entry.gid)
        
        # Size
        data += struct.pack('>I', entry.size)
        
        # SHA-1
        data += bytes.fromhex(entry.sha)
        
        # Flags
        data += struct.pack('>H', entry.flags)
        
        # Path (null-terminated)
        path_bytes = entry.path.encode('utf-8')
        data += path_bytes
        data += b'\x00'
        
        # Padding to 8-byte boundary
        # Entry must be padded to multiple of 8 bytes
        # The padding includes the path null terminator
        entry_len = 62 + len(path_bytes) + 1
        padding_needed = (8 - (entry_len % 8)) % 8
        data += b'\x00' * padding_needed
        
        return data
    
    @staticmethod
    def from_bytes(data: bytes) -> 'Index':
        """
        Parse index from binary format.
        
        Args:
            data: Complete index file content
            
        Returns:
            Index object
        """
        import hashlib
        
        # Verify checksum
        content = data[:-20]
        checksum = data[-20:]
        expected = hashlib.sha1(content).digest()
        
        if checksum != expected:
            raise ValueError("Index checksum mismatch")
        
        # Parse header
        signature = data[0:4]
        if signature != Index.SIGNATURE:
            raise ValueError(f"Invalid index signature: {signature}")
        
        version = struct.unpack('>I', data[4:8])[0]
        entry_count = struct.unpack('>I', data[8:12])[0]
        
        # Create index
        index = Index()
        index.version = version
        
        # Parse entries
        offset = 12
        for _ in range(entry_count):
            entry, offset = Index._decode_entry(data, offset)
            index.entries.append(entry)
        
        return index
    
    @staticmethod
    def _decode_entry(data: bytes, offset: int) -> tuple:
        """
        Decode a single index entry from binary format.
        
        Args:
            data: Complete index file content
            offset: Starting position
            
        Returns:
            Tuple of (IndexEntry, next_offset)
        """
        start_offset = offset
        
        # Timestamps
        ctime_s, ctime_n = struct.unpack('>II', data[offset:offset+8])
        offset += 8
        mtime_s, mtime_n = struct.unpack('>II', data[offset:offset+8])
        offset += 8
        
        # Device and inode
        dev = struct.unpack('>I', data[offset:offset+4])[0]
        offset += 4
        ino = struct.unpack('>I', data[offset:offset+4])[0]
        offset += 4
        
        # Mode
        mode = struct.unpack('>I', data[offset:offset+4])[0]
        offset += 4
        
        # User and group
        uid = struct.unpack('>I', data[offset:offset+4])[0]
        offset += 4
        gid = struct.unpack('>I', data[offset:offset+4])[0]
        offset += 4
        
        # Size
        size = struct.unpack('>I', data[offset:offset+4])[0]
        offset += 4
        
        # SHA-1
        sha_bytes = data[offset:offset+20]
        sha = sha_bytes.hex()
        offset += 20
        
        # Flags
        flags = struct.unpack('>H', data[offset:offset+2])[0]
        offset += 2
        
        # Path (null-terminated)
        null_idx = data.index(b'\x00', offset)
        path = data[offset:null_idx].decode('utf-8')
        offset = null_idx + 1
        
        # Skip padding to 8-byte boundary
        entry_len = offset - start_offset
        padding_needed = (8 - (entry_len % 8)) % 8
        offset += padding_needed
        
        entry = IndexEntry(
            ctime_s=ctime_s, ctime_n=ctime_n,
            mtime_s=mtime_s, mtime_n=mtime_n,
            dev=dev, ino=ino,
            mode=mode,
            uid=uid, gid=gid,
            size=size,
            sha=sha,
            flags=flags,
            path=path
        )
        
        return entry, offset


def read_index(repo_dir: str) -> Index:
    """
    Read the index file from .git/index.
    
    Args:
        repo_dir: Repository root directory
        
    Returns:
        Index object (empty if file doesn't exist)
    """
    index_path = os.path.join(repo_dir, '.git', 'index')
    
    if not os.path.exists(index_path):
        return Index()
    
    with open(index_path, 'rb') as f:
        data = f.read()
    
    return Index.from_bytes(data)


def write_index(repo_dir: str, index: Index):
    """
    Write the index to .git/index.
    
    Args:
        repo_dir: Repository root directory
        index: Index object to write
    """
    index_path = os.path.join(repo_dir, '.git', 'index')
    
    data = index.to_bytes()
    
    with open(index_path, 'wb') as f:
        f.write(data)


def create_index_entry_from_file(file_path: str, sha: str, stage: int = 0) -> IndexEntry:
    """
    Create an index entry from a file in the working directory.
    
    Args:
        file_path: Path to file
        sha: SHA-1 hash of file content
        stage: Stage number (0=normal, 1-3=merge conflict)
        
    Returns:
        IndexEntry
    """
    st = os.stat(file_path)
    
    # Extract timestamps
    ctime_s = int(st.st_ctime)
    ctime_n = int((st.st_ctime - ctime_s) * 1e9)
    mtime_s = int(st.st_mtime)
    mtime_n = int((st.st_mtime - mtime_s) * 1e9)
    
    # Build flags
    # Bits 0-11: path length (if < 0xFFF)
    # Bits 12-13: stage
    path_len = min(len(file_path), 0xFFF)
    flags = (stage << 12) | path_len
    
    return IndexEntry(
        ctime_s=ctime_s, ctime_n=ctime_n,
        mtime_s=mtime_s, mtime_n=mtime_n,
        dev=st.st_dev,
        ino=st.st_ino,
        mode=st.st_mode,
        uid=st.st_uid,
        gid=st.st_gid,
        size=st.st_size,
        sha=sha,
        flags=flags,
        path=file_path
    )
