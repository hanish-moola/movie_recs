# Git LFS Setup Guide

This repository uses Git Large File Storage (LFS) to track large CSV data files.

## Installation

### macOS (using Homebrew)
```bash
brew install git-lfs
git lfs install
```

### Linux
```bash
# Ubuntu/Debian
curl -s https://packagecloud.io/install/repositories/github/git-lfs/script.deb.sh | sudo bash
sudo apt-get install git-lfs
git lfs install

# Or download from: https://git-lfs.github.com/
```

### Windows
Download and install from: https://git-lfs.github.com/

Then run:
```bash
git lfs install
```

## Verification

After installation, verify Git LFS is working:
```bash
git lfs version
```

## Files Tracked via LFS

The following files are tracked via Git LFS:
- `raw_data/*.csv` - All CSV files in the raw_data directory

This is configured in `.gitattributes`.

## Adding New Large Files

If you need to add new large CSV files:

1. Ensure Git LFS is installed and initialized
2. Add files normally:
   ```bash
   git add raw_data/new_file.csv
   git commit -m "Add new data file"
   git push
   ```

Git LFS will automatically handle the files based on the `.gitattributes` configuration.

## Cloning the Repository

When cloning this repository, Git LFS files are automatically downloaded. If you encounter issues:

```bash
git lfs pull
```

## Troubleshooting

### Files not being tracked by LFS
- Ensure `.gitattributes` is committed
- Run `git lfs install` in the repository
- Re-add files: `git rm --cached <file>` then `git add <file>`

### Large files still rejected by GitHub
- Ensure Git LFS is properly installed: `git lfs version`
- Verify files are tracked: `git lfs ls-files`
- Check `.gitattributes` includes the file patterns

### Downloading LFS files
If LFS files aren't downloading automatically:
```bash
git lfs fetch
git lfs checkout
```

## More Information

- Git LFS Documentation: https://git-lfs.github.com/
- GitHub LFS Guide: https://docs.github.com/en/repositories/working-with-files/managing-large-files

