
import os
import fnmatch
import shutil
import subprocess
import tkinter as tk

from pathlib import Path
from datetime import datetime
from tkinter import ttk, filedialog, messagebox, simpledialog


# ---------------- CONFIGURATION ----------------

CATEGORIES = {
    "Documents": [
        ".pdf", ".doc", ".docx", ".txt", ".rtf",
        ".odt", ".xls", ".xlsx", ".csv", ".ppt", ".pptx"
    ],
    "Images": [
        ".jpg", ".jpeg", ".png", ".gif", ".bmp",
        ".svg", ".webp", ".tif", ".tiff"
    ],
    "Videos": [
        ".mp4", ".mkv", ".avi", ".mov", ".wmv", ".webm"
    ],
    "Audio": [
        ".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"
    ],
    "Archives": [
        ".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"
    ]
}


BG = "#f5f6f8"
WHITE = "#ffffff"
TEXT = "#202124"
ACCENT = "#dcecff"


# ---------------- MAIN APPLICATION ----------------

class FileManager:

    def __init__(self, root):

        self.root = root
        self.root.title("File Explorer")
        self.root.geometry("1200x720")
        self.root.minsize(850, 550)
        self.root.configure(bg=BG)

        self.current_path = Path.home()

        self.back_history = []
        self.forward_history = []

        self.clipboard_paths = []
        self.clipboard_action = None

        self.search_var = tk.StringVar()
        self.path_var = tk.StringVar()
        self.status_var = tk.StringVar()

        self.sort_mode = "Name"
        self.show_hidden = tk.BooleanVar(value=False)

        self.setup_style()
        self.create_interface()

        self.navigate(self.current_path, record=False)

    # ---------------- STYLE ----------------

    def setup_style(self):

        style = ttk.Style()

        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=WHITE,
            fieldbackground=WHITE,
            foreground=TEXT,
            rowheight=30,
            font=("Segoe UI", 10)
        )

        style.configure(
            "Treeview.Heading",
            background="#edf0f4",
            foreground=TEXT,
            font=("Segoe UI", 9, "bold"),
            padding=8
        )

        style.map(
            "Treeview",
            background=[("selected", ACCENT)],
            foreground=[("selected", TEXT)]
        )

    # ---------------- BUTTON ----------------

    def make_button(self, parent, label, command):

        return tk.Button(
            parent,
            text=label,
            command=command,
            relief="flat",
            bd=0,
            bg=BG,
            fg=TEXT,
            activebackground="#e2e8f0",
            font=("Segoe UI", 9),
            padx=10,
            pady=7,
            cursor="hand2"
        )

    # ---------------- INTERFACE ----------------

    def create_interface(self):

        # Title bar

        titlebar = tk.Frame(self.root, bg=BG, height=42)
        titlebar.pack(fill="x")
        titlebar.pack_propagate(False)

        tk.Label(
            titlebar,
            text="  📁  File Explorer",
            bg=BG,
            fg=TEXT,
            font=("Segoe UI", 11)
        ).pack(side="left", padx=10)

        self.make_button(
            titlebar, "×", self.root.destroy
        ).pack(side="right")

        # Navigation bar

        navigation = tk.Frame(self.root, bg=BG)
        navigation.pack(fill="x", padx=12, pady=8)

        self.make_button(
            navigation, "←", self.go_back
        ).pack(side="left", padx=2)

        self.make_button(
            navigation, "→", self.go_forward
        ).pack(side="left", padx=2)

        self.make_button(
            navigation, "↑", self.go_up
        ).pack(side="left", padx=2)

        self.make_button(
            navigation, "⟳", self.refresh
        ).pack(side="left", padx=2)

        # Address bar

        address = tk.Frame(
            navigation,
            bg=WHITE,
            highlightbackground="#d5d9df",
            highlightthickness=1
        )

        address.pack(
            side="left",
            fill="x",
            expand=True,
            padx=10
        )

        tk.Label(
            address,
            text=" 📍 ",
            bg=WHITE
        ).pack(side="left")

        self.path_entry = tk.Entry(
            address,
            textvariable=self.path_var,
            relief="flat",
            bg=WHITE,
            font=("Segoe UI", 10)
        )

        self.path_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=5,
            ipady=7
        )

        self.path_entry.bind(
            "<Return>", self.go_to_path
        )

        # Search bar

        search_frame = tk.Frame(
            navigation,
            bg=WHITE,
            highlightbackground="#d5d9df",
            highlightthickness=1
        )

        search_frame.pack(side="right")

        tk.Label(
            search_frame,
            text=" 🔍 ",
            bg=WHITE
        ).pack(side="left")

        self.search_entry = tk.Entry(
            search_frame,
            textvariable=self.search_var,
            relief="flat",
            bg=WHITE,
            font=("Segoe UI", 10),
            width=22
        )

        self.search_entry.pack(
            side="left",
            padx=5,
            ipady=7
        )

        self.search_entry.bind(
            "<KeyRelease>", lambda e: self.refresh_files()
        )

        # Command toolbar

        toolbar = tk.Frame(
            self.root,
            bg=WHITE,
            height=48,
            highlightbackground="#e0e3e8",
            highlightthickness=1
        )

        toolbar.pack(fill="x", padx=12)
        toolbar.pack_propagate(False)

        commands = [
            ("＋ New folder", self.create_folder),
            ("✂ Cut", self.cut_selected),
            ("▢ Copy", self.copy_selected),
            ("▣ Paste", self.paste_items),
            ("✎ Rename", self.rename_selected),
            ("🗑 Delete", self.delete_selected),
            ("↗ Move to", self.move_selected),
            ("⧉ Copy to", self.copy_to_folder),
            ("Organize", self.organize_files)
        ]

        for label, action in commands:

            self.make_button(
                toolbar, label, action
            ).pack(side="left", padx=2, pady=4)

        # Main content

        body = tk.Frame(self.root, bg=BG)
        body.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=10
        )

        # Sidebar

        sidebar = tk.Frame(
            body,
            bg=BG,
            width=200
        )

        sidebar.pack(side="left", fill="y", padx=(0, 10))
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="Home",
            bg=BG,
            fg="#667085",
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", padx=12, pady=8)

        shortcuts = [
            ("🏠 Home", Path.home()),
            ("🖥 Desktop", Path.home() / "Desktop"),
            ("⬇ Downloads", Path.home() / "Downloads"),
            ("📄 Documents", Path.home() / "Documents"),
            ("🖼 Pictures", Path.home() / "Pictures"),
            ("🎵 Music", Path.home() / "Music"),
            ("🎬 Videos", Path.home() / "Videos"),
            ("💽 File system", Path("/"))
        ]

        for label, path in shortcuts:

            tk.Button(
                sidebar,
                text=label,
                anchor="w",
                command=lambda p=path: self.navigate(p),
                relief="flat",
                bg=BG,
                fg=TEXT,
                activebackground="#e2e8f0",
                font=("Segoe UI", 10),
                padx=12,
                pady=8
            ).pack(fill="x", padx=4)

        # File listing area

        content = tk.Frame(
            body,
            bg=WHITE,
            highlightbackground="#e0e3e8",
            highlightthickness=1
        )

        content.pack(
            side="left",
            fill="both",
            expand=True
        )

        heading = tk.Frame(content, bg=WHITE)
        heading.pack(fill="x", padx=12, pady=12)

        self.location_label = tk.Label(
            heading,
            text="Home",
            bg=WHITE,
            fg=TEXT,
            font=("Segoe UI", 13, "bold")
        )

        self.location_label.pack(side="left")

        # Sorting controls

        tk.Label(
            heading,
            text="Sort by:",
            bg=WHITE
        ).pack(side="right", padx=5)

        self.sort_box = ttk.Combobox(
            heading,
            values=["Name", "Size", "Date", "Extension"],
            state="readonly",
            width=12
        )

        self.sort_box.set("Name")
        self.sort_box.pack(side="right")

        self.sort_box.bind(
            "<<ComboboxSelected>>",
            self.change_sort
        )

        # Treeview

        table_frame = tk.Frame(content, bg=WHITE)
        table_frame.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=5
        )

        columns = (
            "name",
            "date",
            "type",
            "size"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="extended"
        )

        self.tree.heading("name", text="Name")
        self.tree.heading("date", text="Date modified")
        self.tree.heading("type", text="Type")
        self.tree.heading("size", text="Size")

        self.tree.column("name", width=350)
        self.tree.column("date", width=170)
        self.tree.column("type", width=130)
        self.tree.column("size", width=100, anchor="e")

        self.tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        scrollbar.pack(side="right", fill="y")

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.tree.bind(
            "<Double-1>", self.open_selected
        )

        self.tree.bind(
            "<Button-3>", self.show_context_menu
        )

        self.tree.bind(
            "<Delete>", lambda e: self.delete_selected()
        )

        self.tree.bind(
            "<Control-c>", lambda e: self.copy_selected()
        )

        self.tree.bind(
            "<Control-x>", lambda e: self.cut_selected()
        )

        self.tree.bind(
            "<Control-v>", lambda e: self.paste_items()
        )

        self.tree.bind(
            "<F2>", lambda e: self.rename_selected()
        )

        # Status bar

        status = tk.Frame(self.root, bg=BG)
        status.pack(fill="x", padx=14, pady=6)

        tk.Label(
            status,
            textvariable=self.status_var,
            bg=BG,
            fg="#667085",
            font=("Segoe UI", 9)
        ).pack(side="left")

        tk.Checkbutton(
            status,
            text="Show hidden files",
            variable=self.show_hidden,
            command=self.refresh_files,
            bg=BG,
            activebackground=BG
        ).pack(side="right")

        # Right-click menu

        self.context_menu = tk.Menu(
            self.root,
            tearoff=0
        )

        self.context_menu.add_command(
            label="Open",
            command=self.open_selected
        )

        self.context_menu.add_separator()

        self.context_menu.add_command(
            label="Cut",
            command=self.cut_selected
        )

        self.context_menu.add_command(
            label="Copy",
            command=self.copy_selected
        )

        self.context_menu.add_command(
            label="Paste",
            command=self.paste_items
        )

        self.context_menu.add_separator()

        self.context_menu.add_command(
            label="Rename",
            command=self.rename_selected
        )

        self.context_menu.add_command(
            label="Delete",
            command=self.delete_selected
        )

        self.context_menu.add_command(
            label="Properties",
            command=self.show_properties
        )

    # ---------------- NAVIGATION ----------------

    def navigate(self, path, record=True):

        path = Path(path).expanduser()

        try:
            path = path.resolve(strict=True)

            if not path.is_dir():
                messagebox.showwarning(
                    "Invalid folder",
                    "Please select a folder."
                )
                return

            list(path.iterdir())

        except OSError as error:

            messagebox.showerror(
                "Navigation error", str(error)
            )
            return

        if record and path != self.current_path:

            self.back_history.append(self.current_path)
            self.forward_history.clear()

        self.current_path = path

        self.path_var.set(str(path))
        self.location_label.config(
            text=path.name or str(path)
        )

        self.search_var.set("")

        self.refresh_files()

    def go_to_path(self, event=None):

        self.navigate(
            self.path_var.get().strip()
        )

    def go_back(self):

        if self.back_history:

            path = self.back_history.pop()
            self.forward_history.append(self.current_path)

            self.navigate(path, record=False)

    def go_forward(self):

        if self.forward_history:

            path = self.forward_history.pop()
            self.back_history.append(self.current_path)

            self.navigate(path, record=False)

    def go_up(self):

        parent = self.current_path.parent

        if parent != self.current_path:
            self.navigate(parent)

    def refresh(self):
        self.refresh_files()

    # ---------------- FILE DISPLAY ----------------

    def format_size(self, size):

        for unit in ["B", "KB", "MB", "GB", "TB"]:

            if size < 1024:

                return (
                    f"{size} {unit}"
                    if unit == "B"
                    else f"{size:.1f} {unit}"
                )

            size /= 1024

        return f"{size:.1f} TB"

    def refresh_files(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        pattern = self.search_var.get().strip() or "*"

        items = []

        try:

            for path in self.current_path.iterdir():

                if (
                    not self.show_hidden.get()
                    and path.name.startswith(".")
                ):
                    continue

                if not fnmatch.fnmatch(
                    path.name.casefold(),
                    pattern.casefold()
                ):
                    continue

                try:

                    stat = path.stat()

                    items.append({
                        "path": path,
                        "name": path.name,
                        "directory": path.is_dir(),
                        "size": stat.st_size,
                        "date": stat.st_mtime,
                        "extension": (
                            "File folder"
                            if path.is_dir()
                            else path.suffix.lower() or "File"
                        )
                    })

                except OSError:
                    continue

        except OSError as error:

            messagebox.showerror(
                "Read error", str(error)
            )

        # Sort folders first

        if self.sort_mode == "Name":

            items.sort(
                key=lambda x: (
                    not x["directory"],
                    x["name"].casefold()
                )
            )

        elif self.sort_mode == "Size":

            items.sort(
                key=lambda x: (
                    not x["directory"],
                    x["size"]
                )
            )

        elif self.sort_mode == "Date":

            items.sort(
                key=lambda x: (
                    not x["directory"],
                    -x["date"]
                )
            )

        elif self.sort_mode == "Extension":

            items.sort(
                key=lambda x: (
                    not x["directory"],
                    x["extension"],
                    x["name"].casefold()
                )
            )

        for item in items:

            modified = datetime.fromtimestamp(
                item["date"]
            ).strftime("%d-%m-%Y %H:%M")

            if item["directory"]:

                display_name = "📁  " + item["name"]
                size = ""

            else:

                display_name = "📄  " + item["name"]

                size = self.format_size(
                    item["size"]
                )

            self.tree.insert(
                "",
                "end",
                iid=str(item["path"]),
                values=(
                    display_name,
                    modified,
                    item["extension"],
                    size
                )
            )

        self.status_var.set(
            f"{len(items)} item(s) | {self.current_path}"
        )

    def change_sort(self, event=None):

        self.sort_mode = self.sort_box.get()
        self.refresh_files()

    # ---------------- OPEN FILES ----------------

    def selected_paths(self):

        return [
            Path(item)
            for item in self.tree.selection()
        ]

    def open_selected(self, event=None):

        selected = self.selected_paths()

        if not selected:
            return

        path = selected[0]

        if path.is_dir():

            self.navigate(path)

        else:

            try:

                if hasattr(os, "startfile"):

                    os.startfile(str(path))

                else:

                    subprocess.Popen([
                        "xdg-open", str(path)
                    ])

            except Exception as error:

                messagebox.showerror(
                    "Open error", str(error)
                )

    # ---------------- CREATE FOLDER ----------------

    def create_folder(self):

        name = simpledialog.askstring(
            "New folder",
            "Enter folder name:",
            parent=self.root
        )

        if not name:
            return

        if Path(name).name != name or name in {".", ".."}:

            messagebox.showwarning(
                "Invalid name",
                "Enter a simple folder name."
            )
            return

        try:

            (self.current_path / name).mkdir(
                exist_ok=False
            )

            self.refresh_files()

        except FileExistsError:

            messagebox.showerror(
                "Error",
                "An item with this name already exists."
            )

        except OSError as error:

            messagebox.showerror(
                "Create error", str(error)
            )

    # ---------------- RENAME ----------------

    def rename_selected(self):

        selected = self.selected_paths()

        if len(selected) != 1:

            messagebox.showinfo(
                "Rename",
                "Select exactly one item."
            )
            return

        source = selected[0]

        new_name = simpledialog.askstring(
            "Rename",
            "Enter new name:",
            initialvalue=source.name,
            parent=self.root
        )

        if not new_name or new_name == source.name:
            return

        if Path(new_name).name != new_name or new_name in {".", ".."}:

            messagebox.showwarning(
                "Invalid name",
                "Enter a simple file or folder name."
            )
            return

        target = source.with_name(new_name)

        if target.exists():

            messagebox.showerror(
                "Error",
                "That name already exists."
            )
            return

        try:

            source.rename(target)
            self.refresh_files()

        except OSError as error:

            messagebox.showerror(
                "Rename error", str(error)
            )

    # ---------------- COPY AND CUT ----------------

    def copy_selected(self):

        paths = self.selected_paths()

        if paths:

            self.clipboard_paths = paths
            self.clipboard_action = "copy"

            self.status_var.set(
                f"{len(paths)} item(s) copied"
            )

    def cut_selected(self):

        paths = self.selected_paths()

        if paths:

            self.clipboard_paths = paths
            self.clipboard_action = "cut"

            self.status_var.set(
                f"{len(paths)} item(s) selected to move"
            )

    def is_inside(self, source, destination):

        try:

            source = source.resolve()
            destination = destination.resolve()

            return (
                source == destination
                or source in destination.parents
            )

        except OSError:
            return False

    def transfer_items(self, sources, destination, action):

        destination = Path(destination)

        if not destination.is_dir():

            messagebox.showerror(
                "Error",
                "Destination folder does not exist."
            )
            return

        completed = 0
        skipped = 0

        for source in sources:

            target = destination / source.name

            if source.is_dir() and self.is_inside(
                source, destination
            ):

                skipped += 1
                continue

            # Never overwrite existing files.

            if target.exists():

                skipped += 1
                continue

            try:

                if action == "copy":

                    if source.is_dir():

                        shutil.copytree(source, target)

                    else:

                        shutil.copy2(source, target)

                else:

                    shutil.move(
                        str(source),
                        str(target)
                    )

                completed += 1

            except OSError as error:

                messagebox.showerror(
                    "Transfer error",
                    f"{source.name}: {error}"
                )

        self.refresh_files()

        messagebox.showinfo(
            "Operation completed",
            f"Completed: {completed}\nSkipped: {skipped}"
        )

    def paste_items(self):

        if not self.clipboard_paths:
            return

        action = self.clipboard_action or "copy"

        if action == "cut":

            if not messagebox.askyesno(
                "Confirm move",
                f"Move {len(self.clipboard_paths)} item(s) here?"
            ):
                return

        self.transfer_items(
            self.clipboard_paths,
            self.current_path,
            action
        )

        if action == "cut":

            self.clipboard_paths = []
            self.clipboard_action = None

    # ---------------- MOVE AND COPY TO ----------------

    def move_selected(self):

        selected = self.selected_paths()

        if not selected:
            return

        destination = filedialog.askdirectory(
            title="Choose destination folder"
        )

        if destination:

            if messagebox.askyesno(
                "Confirm move",
                f"Move {len(selected)} selected item(s)?"
            ):

                self.transfer_items(
                    selected,
                    destination,
                    "move"
                )

    def copy_to_folder(self):

        selected = self.selected_paths()

        if not selected:
            return

        destination = filedialog.askdirectory(
            title="Choose copy destination"
        )

        if destination:

            self.transfer_items(
                selected,
                destination,
                "copy"
            )

    # ---------------- DELETE ----------------

    def delete_selected(self):

        selected = self.selected_paths()

        if not selected:
            return

        if not messagebox.askyesno(
            "Confirm permanent deletion",
            f"Delete {len(selected)} selected item(s) permanently?\n\n"
            "This action cannot be undone."
        ):
            return

        deleted = 0

        for path in selected:

            try:

                if path.is_dir():

                    shutil.rmtree(path)

                else:

                    path.unlink()

                deleted += 1

            except OSError as error:

                messagebox.showerror(
                    "Delete error",
                    f"{path.name}: {error}"
                )

        self.refresh_files()

        messagebox.showinfo(
            "Delete",
            f"Deleted {deleted} item(s)."
        )

    # ---------------- AUTOMATIC ORGANIZATION ----------------

    def organize_files(self):

        if not messagebox.askyesno(
            "Organize files",
            "Organize supported files in this folder?\n\n"
            "Files will be moved into category folders."
        ):
            return

        moved = 0
        skipped = 0

        try:

            files = list(self.current_path.iterdir())

        except OSError as error:

            messagebox.showerror(
                "Error", str(error)
            )
            return

        for source in files:

            if not source.is_file():
                continue

            if source.name.startswith("."):
                continue

            category = None

            for folder, extensions in CATEGORIES.items():

                if source.suffix.lower() in extensions:

                    category = folder
                    break

            if not category:
                continue

            destination_folder = (
                self.current_path / category
            )

            destination = (
                destination_folder / source.name
            )

            try:

                destination_folder.mkdir(
                    exist_ok=True
                )

                if destination.exists():

                    skipped += 1
                    continue

                shutil.move(
                    str(source),
                    str(destination)
                )

                moved += 1

            except OSError as error:

                messagebox.showerror(
                    "Organization error",
                    f"{source.name}: {error}"
                )

        self.refresh_files()

        messagebox.showinfo(
            "Organization complete",
            f"Files organized: {moved}\nSkipped: {skipped}"
        )

    # ---------------- PROPERTIES ----------------

    def show_properties(self):

        selected = self.selected_paths()

        if len(selected) != 1:
            return

        path = selected[0]

        try:

            stat = path.stat()

            size = (
                "Folder"
                if path.is_dir()
                else self.format_size(stat.st_size)
            )

            modified = datetime.fromtimestamp(
                stat.st_mtime
            ).strftime("%Y-%m-%d %H:%M:%S")

            messagebox.showinfo(
                "Properties",
                f"Name: {path.name}\n"
                f"Location: {path.parent}\n"
                f"Size: {size}\n"
                f"Modified: {modified}"
            )

        except OSError as error:

            messagebox.showerror(
                "Properties error", str(error)
            )

    # ---------------- RIGHT CLICK ----------------

    def show_context_menu(self, event):

        row = self.tree.identify_row(event.y)

        if row:

            if row not in self.tree.selection():

                self.tree.selection_set(row)

            self.context_menu.tk_popup(
                event.x_root,
                event.y_root
            )

    # ---------------- END ----------------


if __name__ == "__main__":

    root = tk.Tk()

    app = FileManager(root)

    root.mainloop()
