# paths.py

from pathlib import Path


def show_structure(folder_path=".", indent=""):
    path = Path(folder_path)

    if not path.exists():
        print(f"❌ Path does not exist: {folder_path}")
        return

    print(f"\n📂 Scanning: {path.resolve()}\n")

    def walk(current_path, prefix=""):
        items = sorted(current_path.iterdir(), key=lambda x: (x.is_file(), x.name.lower()))

        for index, item in enumerate(items):
            connector = "└── " if index == len(items) - 1 else "├── "

            print(prefix + connector + item.name)

            if item.is_dir():
                extension = "    " if index == len(items) - 1 else "│   "
                walk(item, prefix + extension)

    walk(path)


folder_path = "."

show_structure(folder_path)