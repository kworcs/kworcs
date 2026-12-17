# Kworcs
**Knowledge Work Orchestration System**

Version 0.1.0.dev0

## About kworcs

Kworcs is a desktop application for organising knowledge work. It combines task management, time tracking, knowledge management and Markdown vault management in an integrated environment.

Kworcs provides a structured workspace for planning, organising and tracking work while maintaining an accessible, filesystem-based knowledge repository.

## Features

- **Task management** – Organise work into a hierarchical structure.
- **Time tracking** – Track time spent on activities and tasks.
- **Knowledge management** – Maintain an integrated knowledge base.
- **Markdown vault management** – Organise and restructure Markdown-based knowledge repositories through the application.
- **Local data storage** – Store application data locally in an SQLite database.
- Obsidian **integration** – Integrate with Obsidian for Markdown document editing and access to the knowledge repository.


## Project Status

Kworcs is under active development.

Version 0.1.0.dev0 is the first public release on GitHub. The application is functional, but development is ongoing and additional features and improvements are planned.

## Installation

Kworcs is currently distributed as source code and must be installed locally.

### Runtime requirements
- Linux (tested on Xubuntu)
- Python 3.12
- Tkinter
- Obsidian - Required for Markdown document editing. If Obsidian is not installed, Kworcs will prompt the user to download it.
- xprintidle

### Build requirements
- Git
- Make
- Python virtual environment support
- Python build package

On Ubuntu-based distributions, Tkinter may need to be installed separately through the system package manager.

Additional Python dependencies are defined in `pyproject.toml`.

### Install from source

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/kworcs.git
cd kworcs
```

Create and activate a virtual environment:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Install the build dependency:

```bash
python -m pip install build
```

Build the wheel using the Makefile:

```bash
make build
```

Install the resulting wheel:

```bash
python -m pip install dist/*.whl
```

### Launching Kworcs

After installation, the Kworcs command-line entry point can be used to launch the application:

```bash
kwg
```

The virtual environment must be activated, or its executable directory must otherwise be available.

## Usage

Kworcs is a desktop application. On first launch, follow the application prompts to begin creating tasks.

## Known Limitations

- Distributed as source code only; binary builds and platform-specific packages are planned
- Currently only tested on Linux
- Document launching and Markdown vault management are still undergoing testing and stabilisation.

## Development

Kworcs is written in Python.

The repository includes automated tests and a Makefile with development and testing targets.

## License

Kworcs is released under the MIT License. See [LICENSE](LICENSE) for details.