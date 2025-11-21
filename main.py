import os
import argparse
from datetime import datetime
from src.scraper import GitHubRepoScraper
from config import MAX_FILE_SIZE, EXCLUDED_EXTENSIONS, EXCLUDED_DIRS, INCLUDED_EXTENSIONS, OUTPUT_DIR
from config import CUSTOM_EXCLUDED_FILES, CUSTOM_EXCLUDED_DIRS

def ensure_dirs():
    """Ensure necessary directories exist"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

def extract_branch_from_url(url: str) -> tuple:
    """Extract branch from GitHub URL if present"""
    if '/tree/' in url:
        parts = url.split('/tree/')
        base_url = parts[0]
        branch_path = parts[1]
        branch = branch_path.split('/')[0]  # Get only branch name, ignore subpaths
        return base_url, branch
    return url, None

def parse_exclusions(exclude_args):
    """Parse exclusion arguments into files and directories"""
    excluded_files = set()
    excluded_dirs = set()
    
    if exclude_args:
        for exclusion in exclude_args:
            # Check if it's likely a directory (ends with / or contains path separator)
            if exclusion.endswith('/') or '/' in exclusion:
                excluded_dirs.add(exclusion.rstrip('/'))
            else:
                excluded_files.add(exclusion)
    
    return excluded_files, excluded_dirs

def main():
    parser = argparse.ArgumentParser(description='Scrape GitHub repository contents to a single file')
    parser.add_argument('target', help='GitHub repository URL or local path')
    parser.add_argument('-o', '--output', help='Output filename', default=None)
    parser.add_argument('-b', '--branch', help='Specific branch to scrape', default=None)
    parser.add_argument('--local', action='store_true', help='Treat target as local path')
    parser.add_argument('--max-size', type=int, default=MAX_FILE_SIZE, 
                       help=f'Maximum file size in bytes (default: {MAX_FILE_SIZE})')
    parser.add_argument('--exclude', nargs='+', help='Exclude specific files or directories (supports wildcards)')
    parser.add_argument('--exclude-file', help='File containing list of patterns to exclude (one per line)')
    parser.add_argument('--no-default-excludes', action='store_true', help='Disable default exclusions')
    
    args = parser.parse_args()
    
    # Ensure directories exist
    ensure_dirs()
    
    # Extract branch from URL if not explicitly provided
    target_url = args.target
    branch = args.branch
    
    if not branch and not args.local:
        target_url, extracted_branch = extract_branch_from_url(args.target)
        if extracted_branch:
            branch = extracted_branch
            print(f"Detected branch from URL: {branch}")
    
    # Parse exclusions
    excluded_files, excluded_dirs = parse_exclusions(args.exclude)
    
    # Add exclusions from file if provided
    if args.exclude_file and os.path.exists(args.exclude_file):
        with open(args.exclude_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    if line.endswith('/') or '/' in line:
                        excluded_dirs.add(line.rstrip('/'))
                    else:
                        excluded_files.add(line)
    
    # Combine with default exclusions unless disabled
    if not args.no_default_excludes:
        excluded_files.update(CUSTOM_EXCLUDED_FILES)
        excluded_dirs.update(CUSTOM_EXCLUDED_DIRS)
    
    # Generate output filename
    if not args.output:
        if args.local:
            repo_name = os.path.basename(args.target)
        else:
            repo_name = target_url.split('/')[-1].replace('.git', '')
        
        # Add branch to filename if specified
        if branch:
            repo_name = f"{repo_name}_{branch}"
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        args.output = f"{OUTPUT_DIR}/{repo_name}_{timestamp}.txt"
    
    # Initialize scraper
    scraper = GitHubRepoScraper(
        max_file_size=args.max_size,
        excluded_extensions=EXCLUDED_EXTENSIONS,
        excluded_dirs=EXCLUDED_DIRS,
        included_extensions=INCLUDED_EXTENSIONS,
        custom_excluded_files=excluded_files,
        custom_excluded_dirs=excluded_dirs
    )
    
    try:
        if args.local:
            # Scrape local repository
            combined_content = scraper.scrape_local_repository(args.target, branch)
        else:
            # Scrape from GitHub URL
            combined_content = scraper.scrape_repository(target_url, branch)
        
        # Write to file
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(combined_content)
        
        print(f"Repository content successfully written to: {args.output}")
        print(f"Total files processed: {len(scraper.processed_files)}")
        if scraper.skipped_files:
            print(f"Total files skipped: {len(scraper.skipped_files)}")
        
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())