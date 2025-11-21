# GitHub Repository Scraper

A Python tool that clones any GitHub repository (including specific branches) and scrapes all text-based files into a single organized text file with flexible exclusion options.

DISCLAIMER: "Developed for personal use for automated state recovery - local backup"

## Features

- **Branch Support**: Scrape specific branches from GitHub URLs
- **Flexible Exclusions**: Exclude specific files, directories, or patterns
- **Local Cloning**: Uses `git clone` for reliable, fast access without API limits
- **Smart Filtering**: Excludes binary files, large files, and development directories
- **Progress Tracking**: Visual progress with tqdm
- **Clean Output**: Organized with file headers and summary

## Installation

```bash
git clone https://github.com/yourusername/github-repo-scraper.git
cd github-repo-scraper
pip install -r requirements.txt
```

## Usage Examples

### Basic Repository Scraping

```bash
# Scrape main branch of a repository
python main.py https://github.com/owner/repository

# Scrape a specific branch using GitHub URL pattern
python main.py https://github.com/owner/repository/tree/develop

# Scrape with explicit branch flag
python main.py https://github.com/owner/repository -b feature-branch

# Scrape local repository
python main.py /path/to/local/repo --local

# Specify custom output file
python main.py https://github.com/owner/repository -o my_output.txt
```

### Real-World Examples

```bash
# Scrape a machine learning project
python main.py https://github.com/suriyahgit/era5_downscaler/tree/unet -o era5_unet.txt

# Scrape a web framework
python main.py https://github.com/django/django -b main -o django_main.txt

# Scrape a JavaScript library
python main.py https://github.com/axios/axios/tree/v1.x -o axios_v1.txt

# Scrape your own local project
python main.py /home/user/my-project --local -o project_dump.txt
```

### Exclusion Examples

```bash
# Exclude specific files
python main.py https://github.com/owner/repo --exclude "package-lock.json" "yarn.lock"

# Exclude directories
python main.py https://github.com/owner/repo --exclude "tests/" "docs/" "node_modules/"

# Exclude with wildcards
python main.py https://github.com/owner/repo --exclude "*.min.js" "*.min.css" "test_*.py"

# Exclude from file
python main.py https://github.com/owner/repo --exclude-file .scraper-exclude

# Disable default exclusions
python main.py https://github.com/owner/repo --no-default-excludes

# Combine multiple exclusion methods
python main.py https://github.com/owner/repo --exclude "tests/" "*.log" --exclude-file custom-excludes.txt
```

### Advanced Scenarios

```bash
# Scrape without test files and documentation
python main.py https://github.com/suriyahgit/era5_downscaler/tree/unet \
  --exclude "tests/" "docs/" "*.test.js" "*.spec.py" -o clean_code.txt

# Scrape only source code, exclude all config and build files
python main.py https://github.com/owner/repo \
  --exclude "node_modules/" "dist/" "build/" "*.config.js" "webpack.*" ".github/" \
  -o source_only.txt

# Scrape with custom file size limit
python main.py https://github.com/owner/repo --max-size 500000 -o small_files.txt

# Scrape local repository and switch branch
python main.py /home/user/my-project --local -b develop --exclude "tests/" -o develop_branch.txt
```

### Using Exclusion Files

Create a `.scraper-exclude` file:
```bash
# Exclude directories
tests/
docs/
node_modules/
dist/
build/
.coverage/
.venv/

# Exclude files
package-lock.json
yarn.lock
*.min.js
*.min.css
*.log
*.pyc

# Exclude specific patterns
*.spec.js
*.test.py
*.config.js
webpack.*
Dockerfile*
```

Then use it:
```bash
python main.py https://github.com/owner/repo --exclude-file .scraper-exclude -o clean_output.txt
```

### Python API Usage

You can also use the scraper directly in Python:

```python
from src.scraper import GitHubRepoScraper

# Initialize scraper with custom options
scraper = GitHubRepoScraper(
    max_file_size=500*1024,  # 500KB limit
    custom_excluded_files={'package-lock.json', '*.min.js'},
    custom_excluded_dirs={'tests', 'node_modules', 'dist'}
)

# Scrape a repository
content = scraper.scrape_repository(
    "https://github.com/suriyahgit/era5_downscaler/tree/unet"
)

# Save to file
with open("output.txt", "w", encoding="utf-8") as f:
    f.write(content)

print(f"Processed {len(scraper.processed_files)} files")
```

### Output Example

The generated file will look like:
```
================================================================================
REPOSITORY SCRAPING SUMMARY
================================================================================
Repository: https://github.com/suriyahgit/era5_downscaler/tree/unet
Branch: unet
Total files processed: 47
Total files skipped: 12
Total size: 245.67 KB

Skipped files (12):
  - tests/test_model.py
  - docs/api.md
  - package-lock.json
  - ...

Processed files:
  - src/model.py (2456 bytes)
  - src/utils.py (1876 bytes)
  - README.md (1245 bytes)
  - ...

================================================================================

================================================================================
FILE: src/model.py
================================================================================
import torch
import torch.nn as nn

class UNet(nn.Module):
    def __init__(self):
        super().__init__()
        # Model implementation...

================================================================================

================================================================================
FILE: src/utils.py
================================================================================
import numpy as np

def preprocess_data(data):
    # Utility functions...
```

## Default Exclusions

The tool automatically excludes:
- Binary files (images, videos, executables)
- Large files (>1MB)
- Development directories (`.git`, `node_modules`, `__pycache__`, etc.)
- Common generated files (`package-lock.json`, `yarn.lock`)

## Configuration

Modify `config.py` to customize default behavior:
- `MAX_FILE_SIZE`: Maximum file size to process
- `EXCLUDED_EXTENSIONS`: File extensions to skip
- `EXCLUDED_DIRS`: Directories to exclude
- `CUSTOM_EXCLUDED_FILES`: Default file patterns to exclude
- `CUSTOM_EXCLUDED_DIRS`: Default directories to exclude

## Tips

- Use `--exclude-file` for complex projects with many exclusions
- Combine branch and exclusion options for focused scraping
- Check the summary in the output file to see what was skipped
- Use `--max-size` for repositories with large data files
- The tool creates timestamped output files by default to avoid overwriting

This tool is perfect for:
- Code analysis and documentation
- Creating training data for AI models
- Archiving specific versions of code
- Code review preparation
- Educational purposes