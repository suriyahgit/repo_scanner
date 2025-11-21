import os

# Configuration
MAX_FILE_SIZE = 1024 * 1024  # 1MB max file size to avoid large files
EXCLUDED_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.ico', '.svg', '.pdf', 
                      '.exe', '.dll', '.so', '.bin', '.zip', '.tar', '.gz',
                      '.mp4', '.mp3', '.wav', '.avi', '.mov'}
EXCLUDED_DIRS = {'.git', '__pycache__', 'node_modules', 'vendor', 'dist', 'build', '.vscode', '.idea'}
INCLUDED_EXTENSIONS = {'.py', '.js', '.java', '.cpp', '.c', '.h', '.hpp', '.html', '.css', 
                      '.md', '.txt', '.json', '.xml', '.yaml', '.yml', '.rb', '.php',
                      '.ts', '.jsx', '.tsx', '.vue', '.swift', '.kt', '.rs', '.go',
                      '.sh', '.bash', '.zsh', '.ps1', '.bat', '.csv', '.sql', '.r', '.m'}

# Custom exclusions (can be overridden via command line)
CUSTOM_EXCLUDED_FILES = {
    # Add files you always want to exclude
    'package-lock.json',
    'yarn.lock',
    '*.min.js',
    '*.min.css',
    'prettierrc.toml',
    'AUTHORS.md',
    'CHANGELOG',
    'CODEOWNERS',
    'CONTRIBUTING.md',
    'COPYRIGHT',
    'LICENSE',
}

CUSTOM_EXCLUDED_DIRS = {
    # Add directories you always want to exclude
    'tests',
    'test',
    '__tests__',
    'coverage',
    '.github',
    '.vscode',
    ''
}

# Paths
TEMP_REPO_DIR = "temp_repos"
OUTPUT_DIR = "outputs"