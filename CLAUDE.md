# CLAUDE.md

This file provides guidance to Claude Code when working with this project.

## Project Overview

- **Name**: V2H Converter (矩阵工)
- **Function**: Convert vertical Excel catalog to horizontal format
- **UI Framework**: PyQt6
- **Language**: Python 3.x

## Project Structure

```
├── catalog_matrix.py        # Main PyQt6 application
├── catalog_matrix_tkinter.py  # Tkinter backup
├── v2h_logo.png          # App logo (1024x1024)
├── requirements.txt     # Python dependencies
├── README.md            # Documentation
├── PRD.md               # Product requirements
├── LICENSE             # MIT License
└── dist/                # Packaged application
    └── v2h_converter/
        └── v2h_converter.exe
```

## Key Functions

- `matrix_builder(letter_list, n_rows, column_n, with_separation, header_row_n, empty_rows_between_groups)` - Builds matrix structure
- `write_to_csv(filename, matrix)` - Writes matrix to CSV

## Running

```bash
# Install dependencies
pip install -r requirements.txt

# Run application
python catalog_matrix.py
```

## Development

```bash
# Package with PyInstaller
pyinstaller catalog_matrix.py --name v2h_converter --distpath dist --noconfirm --onedir --windowed --icon v2h_logo.png
```

## Dependencies

- Python 3.x
- PyQt6>=6.5.0
- pyinstaller>=6.0.0