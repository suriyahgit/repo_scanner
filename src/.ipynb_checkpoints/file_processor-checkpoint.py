import os
import shutil
import fnmatch
from typing import List, Set, Optional
import subprocess
from tqdm import tqdm

class FileProcessor:
    def __init__(self, max_file_size: int = 1024 * 1024, 
                 excluded_extensions: Set[str] = None,
                 excluded_dirs: Set[str] = None,
                 included_extensions: Set[str] = None,
                 custom_excluded_files: Set[str] = None,
                 custom_excluded_dirs: Set[str] = None):
        self.max_file_size = max_file_size
        self.excluded_extensions = excluded_extensions or set()
        self.excluded_dirs = excluded_dirs or set()
        self.included_extensions = included_extensions or set()
        self.custom_excluded_files = custom_excluded_files or set()
        self.custom_excluded_dirs = custom_excluded_dirs or set()
        
    def should_process_file(self, file_path: str, root: str = "") -> bool:
        """Check if file should be processed based on various criteria"""
        full_path = os.path.join(root, file_path) if root else file_path
        
        # Check if file exists and get its size
        try:
            file_size = os.path.getsize(full_path)
            if file_size > self.max_file_size:
                return False
        except OSError:
            return False
        
        # Check file extension
        _, ext = os.path.splitext(file_path.lower())
        
        # If we have included extensions, only process those
        if self.included_extensions:
            if ext not in self.included_extensions:
                return False
        
        # Check excluded extensions
        if ext in self.excluded_extensions:
            return False
        
        # Check custom file exclusions (supports wildcards)
        filename = os.path.basename(file_path)
        for pattern in self.custom_excluded_files:
            if fnmatch.fnmatch(filename, pattern) or fnmatch.fnmatch(file_path, pattern):
                return False
        
        return True
    
    def is_excluded_directory(self, dir_path: str) -> bool:
        """Check if directory should be excluded"""
        dir_name = os.path.basename(dir_path)
        
        # Check standard excluded directories
        if dir_name in self.excluded_dirs:
            return True
        
        # Check custom directory exclusions (supports wildcards)
        for pattern in self.custom_excluded_dirs:
            if fnmatch.fnmatch(dir_name, pattern) or fnmatch.fnmatch(dir_path, pattern):
                return True
        
        return False
    
    def read_file_content(self, file_path: str) -> str:
        """Read file content with proper encoding handling"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            try:
                with open(file_path, 'r', encoding='latin-1') as f:
                    return f.read()
            except Exception as e:
                return f"# Error reading file: Could not decode content - {str(e)}\n"
        except Exception as e:
            return f"# Error reading file: {str(e)}\n"
    
    def format_file_content(self, file_path: str, content: str) -> str:
        """Format file content with header"""
        header = f"\n{'='*80}\n"
        header += f"FILE: {file_path}\n"
        header += f"{'='*80}\n\n"
        return header + content + "\n"


class RepoManager:
    def __init__(self, temp_dir: str = "temp_repos"):
        self.temp_dir = temp_dir
        os.makedirs(temp_dir, exist_ok=True)
    
    def parse_github_url(self, repo_url: str) -> tuple:
        """Parse GitHub URL to extract owner, repo, and branch"""
        # Remove .git if present
        repo_url = repo_url.replace('.git', '')
        
        # Handle branch-specific URLs
        if '/tree/' in repo_url:
            base_url, branch = repo_url.split('/tree/', 1)
            # Remove any additional path after branch
            if '/' in branch:
                branch = branch.split('/')[0]
        else:
            base_url = repo_url
            branch = "main"  # Default branch
        
        # Extract owner and repo from base URL
        if 'github.com/' in base_url:
            parts = base_url.split('github.com/')[-1].split('/')
            if len(parts) >= 2:
                owner, repo_name = parts[0], parts[1]
            else:
                raise ValueError(f"Invalid GitHub URL: {repo_url}")
        else:
            # Assume it's already in owner/repo format
            parts = base_url.split('/')
            if len(parts) >= 2:
                owner, repo_name = parts[-2], parts[-1]
            else:
                raise ValueError(f"Invalid repository format: {repo_url}")
        
        return owner, repo_name, branch
    
    def clone_repository(self, repo_url: str, branch: Optional[str] = None) -> str:
        """Clone repository (with optional branch) and return local path"""
        try:
            owner, repo_name, detected_branch = self.parse_github_url(repo_url)
            
            # Use provided branch or detected branch
            target_branch = branch or detected_branch
            
            repo_full_name = f"{owner}/{repo_name}"
            local_path = os.path.join(self.temp_dir, f"{repo_name}_{target_branch}")
            
            # Remove existing directory if it exists
            if os.path.exists(local_path):
                shutil.rmtree(local_path)
            
            clone_url = f"https://github.com/{repo_full_name}.git"
            
            print(f"Cloning repository: {repo_full_name}")
            print(f"Branch: {target_branch}")
            
            # Clone with specific branch
            try:
                # Try cloning with branch specification
                subprocess.run([
                    'git', 'clone', 
                    '--depth', '1',
                    '--branch', target_branch,
                    clone_url, local_path
                ], check=True, capture_output=True)
            except subprocess.CalledProcessError:
                # If branch doesn't exist, try default branch
                print(f"Branch '{target_branch}' not found, trying default branch...")
                subprocess.run([
                    'git', 'clone', 
                    '--depth', '1',
                    clone_url, local_path
                ], check=True, capture_output=True)
            
            return local_path
            
        except Exception as e:
            raise Exception(f"Failed to clone repository: {str(e)}")
    
    def checkout_branch(self, local_path: str, branch: str) -> bool:
        """Checkout a specific branch in already cloned repository"""
        try:
            # Fetch all branches
            subprocess.run(['git', 'fetch', '--all'], 
                         cwd=local_path, check=True, capture_output=True)
            
            # Try to checkout the branch
            result = subprocess.run(['git', 'checkout', branch], 
                                  cwd=local_path, capture_output=True)
            
            if result.returncode == 0:
                print(f"Switched to branch: {branch}")
                return True
            else:
                print(f"Branch '{branch}' not found")
                return False
                
        except subprocess.CalledProcessError as e:
            print(f"Error checking out branch: {e}")
            return False
    
    def cleanup(self, local_path: str = None):
        """Clean up temporary repositories"""
        if local_path and os.path.exists(local_path):
            shutil.rmtree(local_path)
        elif os.path.exists(self.temp_dir):
            for item in os.listdir(self.temp_dir):
                item_path = os.path.join(self.temp_dir, item)
                if os.path.isdir(item_path):
                    shutil.rmtree(item_path)