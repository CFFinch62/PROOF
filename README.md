# PROOF - Prolog Teaching Environment

PROOF is a comprehensive, standalone integrated development environment (IDE) specifically designed for learning and writing Prolog (SWI-Prolog). It features a dedicated code editor, an integrated file browser, syntax highlighting, and a built-in terminal.

## Features

- **Code Editor**: Syntax highlighting tailored for Prolog keywords, rules, and facts.
- **File Browser**: Easily navigate your project files utilizing FABLE-like enhancements (Home, Up, Bookmarks, double-click to navigate) to open `.pl`, `.pro`, and `.prolog` files.
- **Integrated Terminal**: Built-in Pyte-based terminal for compiling and executing predicates directly in SWI-Prolog.
- **Examples**: Comes with a suite of beginner-friendly Prolog examples.

## Running the Application

1. Make sure Python 3 is installed.
2. Run `setup.sh` to initialize the virtual environment and install dependencies.
3. Launch the IDE by running `run.sh`.

## Building a Release

Use the provided PyInstaller script to package the application into a standalone executable:
```bash
python3 build.py
```
The executable will be located in the `dist/PROOF/` directory.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
