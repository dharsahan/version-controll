"""
Commit object operations.

A commit object represents a snapshot of the entire project at a specific
moment in time, with metadata about the author, committer, and message.
"""

import time
from typing import List, Optional, Tuple
from pygit.objects.base import write_object, read_object


class Commit:
    """
    Represents a Git commit object.
    
    Format (ASCII):
        tree <sha>
        parent <sha>
        parent <sha>
        ...
        author <name> <email> <timestamp> <timezone>
        committer <name> <email> <timestamp> <timezone>
        
        <commit message>
    """
    
    def __init__(
        self,
        tree: str,
        parents: List[str],
        author: str,
        author_email: str,
        author_time: Optional[int] = None,
        author_tz: str = '+0000',
        committer: Optional[str] = None,
        committer_email: Optional[str] = None,
        committer_time: Optional[int] = None,
        committer_tz: str = '+0000',
        message: str = ''
    ):
        """
        Args:
            tree: SHA-1 hash of root tree
            parents: List of parent commit SHA-1 hashes
            author: Author name
            author_email: Author email
            author_time: Unix timestamp (defaults to current time)
            author_tz: Timezone (e.g., '+0000', '-0800')
            committer: Committer name (defaults to author)
            committer_email: Committer email (defaults to author_email)
            committer_time: Unix timestamp (defaults to author_time)
            committer_tz: Timezone (defaults to author_tz)
            message: Commit message
        """
        self.tree = tree
        self.parents = parents
        self.author = author
        self.author_email = author_email
        self.author_time = author_time or int(time.time())
        self.author_tz = author_tz
        self.committer = committer or author
        self.committer_email = committer_email or author_email
        self.committer_time = committer_time or self.author_time
        self.committer_tz = committer_tz
        self.message = message
    
    def to_bytes(self) -> bytes:
        """
        Convert commit to binary format for storage.
        
        Returns:
            ASCII-encoded commit data
        """
        lines = []
        
        # Tree
        lines.append(f"tree {self.tree}")
        
        # Parents
        for parent in self.parents:
            lines.append(f"parent {parent}")
        
        # Author
        lines.append(f"author {self.author} <{self.author_email}> {self.author_time} {self.author_tz}")
        
        # Committer
        lines.append(f"committer {self.committer} <{self.committer_email}> {self.committer_time} {self.committer_tz}")
        
        # Blank line + message
        lines.append('')
        lines.append(self.message)
        
        return '\n'.join(lines).encode('utf-8')
    
    @staticmethod
    def from_bytes(data: bytes) -> 'Commit':
        """
        Parse a commit from binary data.
        
        Args:
            data: Commit object content
            
        Returns:
            Commit object
        """
        content = data.decode('utf-8')
        lines = content.split('\n')
        
        tree = None
        parents = []
        author_line = None
        committer_line = None
        message_start = 0
        
        # Parse headers
        for i, line in enumerate(lines):
            if not line:
                # Blank line marks start of message
                message_start = i + 1
                break
            
            if line.startswith('tree '):
                tree = line[5:]
            elif line.startswith('parent '):
                parents.append(line[7:])
            elif line.startswith('author '):
                author_line = line[7:]
            elif line.startswith('committer '):
                committer_line = line[10:]
        
        # Parse author
        author, author_email, author_time, author_tz = parse_person_line(author_line)
        
        # Parse committer
        committer, committer_email, committer_time, committer_tz = parse_person_line(committer_line)
        
        # Extract message
        message = '\n'.join(lines[message_start:])
        
        return Commit(
            tree=tree,
            parents=parents,
            author=author,
            author_email=author_email,
            author_time=author_time,
            author_tz=author_tz,
            committer=committer,
            committer_email=committer_email,
            committer_time=committer_time,
            committer_tz=committer_tz,
            message=message
        )


def parse_person_line(line: str) -> Tuple[str, str, int, str]:
    """
    Parse a person line (author/committer).
    
    Format: Name <email> timestamp timezone
    
    Args:
        line: Person line from commit
        
    Returns:
        Tuple of (name, email, timestamp, timezone)
    """
    # Find email boundaries
    email_start = line.index('<')
    email_end = line.index('>')
    
    name = line[:email_start].strip()
    email = line[email_start + 1:email_end]
    
    # Parse timestamp and timezone
    rest = line[email_end + 1:].strip().split()
    timestamp = int(rest[0])
    timezone = rest[1] if len(rest) > 1 else '+0000'
    
    return name, email, timestamp, timezone


def create_commit(repo_dir: str, commit: Commit) -> str:
    """
    Create a commit object.
    
    This is equivalent to: git commit-tree
    
    Args:
        repo_dir: Repository root directory
        commit: Commit object
        
    Returns:
        SHA-1 hash of the commit
    """
    content = commit.to_bytes()
    return write_object(repo_dir, 'commit', content)


def read_commit(repo_dir: str, sha: str) -> Commit:
    """
    Read a commit object.
    
    This is equivalent to: git cat-file commit <sha>
    
    Args:
        repo_dir: Repository root directory
        sha: SHA-1 hash of the commit
        
    Returns:
        Commit object
        
    Raises:
        ValueError: If object is not a commit
    """
    obj_type, content = read_object(repo_dir, sha)
    
    if obj_type != 'commit':
        raise ValueError(f"Object {sha} is a {obj_type}, not a commit")
    
    return Commit.from_bytes(content)
