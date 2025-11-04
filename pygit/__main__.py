"""
PyGit - A Git implementation from scratch.

Main CLI entry point.
"""

import sys
import argparse
from pygit.commands.init import cmd_init
from pygit.commands.hash_object import cmd_hash_object
from pygit.commands.cat_file import cmd_cat_file
from pygit.commands.add import cmd_add
from pygit.commands.commit import cmd_commit
from pygit.commands.status import cmd_status
from pygit.commands.log import cmd_log


def main():
    """Main entry point for PyGit CLI."""
    
    # Create main parser
    parser = argparse.ArgumentParser(
        description='PyGit - A Git implementation from scratch',
        prog='pygit'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # init command
    parser_init = subparsers.add_parser('init', help='Initialize a new repository')
    parser_init.add_argument('path', nargs='?', default='.', help='Directory to initialize')
    
    # hash-object command (plumbing)
    parser_hash = subparsers.add_parser('hash-object', help='Compute object ID and optionally create blob')
    parser_hash.add_argument('file', nargs='?', help='File to hash')
    parser_hash.add_argument('-w', action='store_true', help='Write object to database')
    parser_hash.add_argument('--stdin', action='store_true', help='Read from stdin')
    
    # cat-file command (plumbing)
    parser_cat = subparsers.add_parser('cat-file', help='Provide content for repository objects')
    parser_cat.add_argument('-t', '--type', action='store_true', help='Show object type')
    parser_cat.add_argument('-s', '--size', action='store_true', help='Show object size')
    parser_cat.add_argument('-p', '--pretty', action='store_true', dest='p', help='Pretty-print object')
    parser_cat.add_argument('object', help='Object SHA-1 hash')
    
    # add command
    parser_add = subparsers.add_parser('add', help='Add file contents to the index')
    parser_add.add_argument('files', nargs='+', help='Files to add')
    
    # commit command
    parser_commit = subparsers.add_parser('commit', help='Record changes to the repository')
    parser_commit.add_argument('-m', '--message', dest='m', help='Commit message')
    
    # status command
    parser_status = subparsers.add_parser('status', help='Show working tree status')
    
    # log command
    parser_log = subparsers.add_parser('log', help='Show commit logs')
    parser_log.add_argument('--oneline', action='store_true', help='Show one line per commit')
    parser_log.add_argument('-n', type=int, help='Limit number of commits')
    
    # Parse arguments
    args = parser.parse_args()
    
    # Execute command
    if args.command == 'init':
        return cmd_init(args)
    elif args.command == 'hash-object':
        return cmd_hash_object(args)
    elif args.command == 'cat-file':
        return cmd_cat_file(args)
    elif args.command == 'add':
        return cmd_add(args)
    elif args.command == 'commit':
        return cmd_commit(args)
    elif args.command == 'status':
        return cmd_status(args)
    elif args.command == 'log':
        return cmd_log(args)
    else:
        parser.print_help()
        return 1


if __name__ == '__main__':
    sys.exit(main())
