import os
import fnmatch
from typing import List, Optional
from tqdm import tqdm
from .file_processor import FileProcessor, RepoManager

class GitHubRepoScraper:
    def __init__(self, max_file_size: int = 1024 * 1024, 
                 excluded_extensions: set = None,
                 excluded_dirs: set = None,
                 included_extensions: set = None,
                 custom_excluded_files: set = None,
                 custom_excluded_dirs: set = None):
        self.file_processor = FileProcessor(
            max_file_size, excluded_extensions, excluded_dirs, included_extensions,
            custom_excluded_files, custom_excluded_dirs
        )
        self.repo_manager = RepoManager()
        self.processed_files = []
        self.skipped_files = []
        
    def scrape_repository(self, repo_url: str, branch: Optional[str] = None) -> str:
        """Main method to scrape repository and return combined content"""
        print(f"Starting repository scrape: {repo_url}")
        if branch:
            print(f"Target branch: {branch}")
        
        # Show exclusion summary
        self._print_exclusion_summary()
        
        # Clone repository
        local_path = self.repo_manager.clone_repository(repo_url, branch)
        
        try:
            # Get all files recursively
            all_files = self._get_all_files(local_path)
            
            # Process files and get content
            combined_content = self._process_files(local_path, all_files)
            
            # Generate summary
            summary = self._generate_summary(repo_url, local_path, branch)
            
            return summary + combined_content
            
        finally:
            # Cleanup
            self.repo_manager.cleanup(local_path)
    
    def _get_all_files(self, root_dir: str) -> List[str]:
        """Get all files recursively from directory"""
        all_files = []
        self.skipped_files = []
        
        for root, dirs, files in os.walk(root_dir):
            # Remove excluded directories from walk
            dirs[:] = [d for d in dirs if not self.file_processor.is_excluded_directory(os.path.join(root, d))]
            
            for file in files:
                full_path = os.path.join(root, file)
                relative_path = os.path.relpath(full_path, root_dir)
                
                if self.file_processor.should_process_file(relative_path, root_dir):
                    all_files.append(relative_path)
                else:
                    self.skipped_files.append(relative_path)
        
        return all_files
    
    def _process_files(self, root_dir: str, file_paths: List[str]) -> str:
        """Process all files and return combined content"""
        combined_content = []
        
        print(f"Processing {len(file_paths)} files...")
        for file_path in tqdm(file_paths, desc="Reading files"):
            full_path = os.path.join(root_dir, file_path)
            
            content = self.file_processor.read_file_content(full_path)
            formatted_content = self.file_processor.format_file_content(file_path, content)
            
            combined_content.append(formatted_content)
            self.processed_files.append(file_path)
        
        return "".join(combined_content)
    
    def _generate_summary(self, repo_url: str, local_path: str, branch: Optional[str] = None) -> str:
        """Generate summary of scraped files"""
        total_size = sum(os.path.getsize(os.path.join(local_path, f)) for f in self.processed_files)
        
        # Get current branch info
        current_branch = "unknown"
        try:
            git_head_path = os.path.join(local_path, '.git', 'HEAD')
            if os.path.exists(git_head_path):
                with open(git_head_path, 'r') as f:
                    head_content = f.read().strip()
                    if head_content.startswith('ref: refs/heads/'):
                        current_branch = head_content.split('/')[-1]
        except:
            pass
        
        summary = f"{'='*80}\n"
        summary += "REPOSITORY SCRAPING SUMMARY\n"
        summary += f"{'='*80}\n"
        summary += f"Repository: {repo_url}\n"
        summary += f"Branch: {current_branch}\n"
        if branch and branch != current_branch:
            summary += f"Requested branch: {branch}\n"
        summary += f"Total files processed: {len(self.processed_files)}\n"
        summary += f"Total files skipped: {len(self.skipped_files)}\n"
        summary += f"Total size: {total_size / 1024:.2f} KB\n"
        
        # Show skipped files if any
        if self.skipped_files:
            summary += f"\nSkipped files ({len(self.skipped_files)}):\n"
            for file_path in sorted(self.skipped_files)[:20]:  # Show first 20
                summary += f"  - {file_path}\n"
            if len(self.skipped_files) > 20:
                summary += f"  ... and {len(self.skipped_files) - 20} more\n"
        
        summary += f"\nProcessed files:\n"
        for file_path in sorted(self.processed_files):
            file_size = os.path.getsize(os.path.join(local_path, file_path))
            summary += f"  - {file_path} ({file_size} bytes)\n"
        summary += f"{'='*80}\n\n"
        return summary
    
    def _print_exclusion_summary(self):
        """Print summary of exclusion rules"""
        if (self.file_processor.custom_excluded_files or 
            self.file_processor.custom_excluded_dirs):
            print("Custom exclusions applied:")
            
            if self.file_processor.custom_excluded_files:
                print("  Excluded files/patterns:")
                for pattern in sorted(self.file_processor.custom_excluded_files):
                    print(f"    - {pattern}")
            
            if self.file_processor.custom_excluded_dirs:
                print("  Excluded directories/patterns:")
                for pattern in sorted(self.file_processor.custom_excluded_dirs):
                    print(f"    - {pattern}")
            print()
    
    def scrape_local_repository(self, local_path: str, branch: Optional[str] = None) -> str:
        """Scrape an already cloned local repository, optionally switching branches"""
        print(f"Scraping local repository: {local_path}")
        
        if not os.path.exists(local_path):
            raise ValueError(f"Local path does not exist: {local_path}")
        
        # Show exclusion summary
        self._print_exclusion_summary()
        
        # Switch branch if requested
        if branch:
            success = self.repo_manager.checkout_branch(local_path, branch)
            if not success:
                print(f"Warning: Could not switch to branch '{branch}', using current branch")
        
        # Get all files recursively
        all_files = self._get_all_files(local_path)
        
        # Process files and get content
        combined_content = self._process_files(local_path, all_files)
        
        # Generate summary
        summary = self._generate_summary(f"local: {local_path}", local_path, branch)
        
        return summary + combined_content