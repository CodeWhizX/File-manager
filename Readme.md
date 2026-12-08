# Windows 11 Style Python File Manager

A desktop-based file management application developed using **Python and Tkinter**, featuring a graphical user interface inspired by Windows 11 File Explorer.

The application allows users to browse directories, manage files and folders, search using wildcard patterns, sort files, and automatically organize files into categories.

## Features

### 1. File and Folder Management
- Create new folders.
- Rename files and folders.
- Delete files and folders with confirmation.
- Open files using the system's default application.
- Browse directories using the address bar.
- View file properties.

### 2. Copy, Cut and Move
- Copy individual or multiple files and folders.
- Cut and paste selected items.
- Move selected items to another directory.
- Copy selected items to another directory.
- Skip existing destination filenames to prevent accidental overwrites.

### 3. Automatic File Organization

Automatically categorize supported files into separate folders.

| Category | Supported extensions |
|---|---|
| Documents | PDF, DOC, DOCX, TXT, XLS, XLSX, PPT, PPTX, CSV |
| Images | JPG, JPEG, PNG, GIF, BMP, SVG, WEBP |
| Videos | MP4, MKV, AVI, MOV, WMV, WEBM |
| Audio | MP3, WAV, FLAC, AAC, OGG, M4A |
| Archives | ZIP, RAR, 7Z, TAR, GZ, BZ2, XZ |

### 4. Search and Sorting
- Search files using wildcard patterns.
- Sort files by name.
- Sort files by size.
- Sort files by modification date.
- Sort files by extension.
- Show or hide hidden files.

### 5. Graphical User Interface
- Windows 11-inspired interface.
- Navigation sidebar.
- Back, Forward, Up and Refresh navigation.
- Address bar and search bar.
- File details table.
- Right-click context menu.
- File properties.
- Toolbar for common file operations.

## Technologies Used

- **Programming Language:** Python 3
- **GUI Framework:** Tkinter
- **GUI Components:** Tkinter ttk
- **File System:** pathlib, os, shutil
- **Search:** fnmatch
- **Date and Time:** datetime

## Project Structure

```text
file_manager/
│
├── file_manager.py
├── README.md
└── venv/
```

## Installation and Setup

### Prerequisites

- Python 3 installed.
- Tkinter installed.
- Linux, Windows, or another supported desktop environment.

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project Directory

```bash
cd file_manager
```

### 3. Install Tkinter

For Ubuntu or Linux Mint:

```bash
sudo apt update
sudo apt install python3-tk
```

### 4. Create a Virtual Environment

```bash
python3 -m venv venv
```

### 5. Activate the Virtual Environment

```bash
source venv/bin/activate
```

### 6. Run the Application

```bash
python file_manager.py
```

## How to Use

1. Launch the application.
2. Select a directory from the navigation sidebar or enter its path in the address bar.
3. Browse the files and folders.
4. Select files or folders to perform management operations.
5. Use the toolbar or right-click context menu to create, rename, copy, move or delete items.
6. Enter wildcard patterns in the search bar to search for files.
7. Use the sorting options to arrange displayed items.
8. Click **Organize** to automatically categorize supported files.

## Keyboard Shortcuts

| Shortcut | Action |
|---|---|
| Ctrl + C | Copy selected items |
| Ctrl + X | Cut selected items |
| Ctrl + V | Paste items |
| F2 | Rename selected item |
| Delete | Delete selected items |

## Safety Considerations

- Delete operations require user confirmation.
- Move operations require confirmation.
- Existing destination filenames are skipped rather than overwritten.
- Test the application with sample files before managing important directories.
- Deletion is permanent in the current implementation.
- Automatic organization processes files in the selected directory only; it does not recursively organize subdirectories.

## Limitations

- The interface is inspired by Windows 11 File Explorer but is not a pixel-perfect clone.
- The application uses Tkinter rather than native Windows Explorer components.
- Search is limited to the currently selected directory.
- There is no Recycle Bin integration or undo functionality.
- Large file operations do not currently display progress bars.
- The organizer supports only configured file extensions.

## Future Enhancements

- Recycle Bin integration.
- Undo and redo functionality.
- Recursive file searching.
- File previews and image thumbnails.
- Progress bars for copy and move operations.
- Advanced file filtering.
- Multiple file-view modes.
- Improved Windows 11-style icons and navigation.
- Duplicate file detection.

## Learning Outcomes

This project demonstrates practical knowledge of:

- Python GUI application development.
- Object-oriented programming.
- File and directory operations.
- Path and file system management.
- Exception handling.
- File searching and filtering.
- Batch file processing.
- GUI event handling.

## Author

**Md Rizwan**

Python Desktop Application Project

---

*This project was developed for educational and practical learning purposes.*
