"""
git init command - Initialize a new repository.
"""

import os


def init_repository(path: str = '.') -> str:
    """
    Initialize a new Git repository.
    
    Creates the .git directory structure:
    - .git/objects/      (object database)
    - .git/refs/heads/   (branches)
    - .git/refs/tags/    (tags)
    - .git/HEAD          (current branch pointer)
    
    Args:
        path: Directory to initialize (default: current directory)
        
    Returns:
        Path to created repository
    """
    # Get absolute path
    repo_dir = os.path.abspath(path)
    git_dir = os.path.join(repo_dir, '.git')
    
    # Check if already initialized
    if os.path.exists(git_dir):
        raise FileExistsError(f"Repository already exists at {repo_dir}")
    
    # Create directory structure
    os.makedirs(os.path.join(git_dir, 'objects'), exist_ok=True)
    os.makedirs(os.path.join(git_dir, 'refs', 'heads'), exist_ok=True)
    os.makedirs(os.path.join(git_dir, 'refs', 'tags'), exist_ok=True)
    
    # Create HEAD (pointing to master)
    head_path = os.path.join(git_dir, 'HEAD')
    with open(head_path, 'w') as f:
        f.write('ref: refs/heads/master\n')
    
    # Create config file (basic)
    config_path = os.path.join(git_dir, 'config')
    with open(config_path, 'w') as f:
        f.write('[core]\n')
        f.write('\trepositoryformatversion = 0\n')
        f.write('\tfilemode = true\n')
        f.write('\tbare = false\n')
    
    return repo_dir


def cmd_init(args):
    """
    Command handler for 'pygit init'.
    
    Args:
        args: Parsed command-line arguments
    """
    path = args.path if hasattr(args, 'path') and args.path else '.'
    
    try:
        repo_dir = init_repository(path)
        print(f"Initialized empty Git repository in {repo_dir}/.git/")
    except FileExistsError as e:
        print(f"Error: {e}")
        return 1
    
    return 0
