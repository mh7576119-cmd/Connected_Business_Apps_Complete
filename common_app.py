import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3, csv
from pathlib import Path
from datetime import date, datetime

BG = "#f3f6fb"
NAVY = "#17263d"
GREEN = "#1d6f55"
BLUE = "#2563a6"
RED = "#b64242"

class ConnectedApp(tk.Tk):
    APP_TITLE = "Business Application"
    DB_NAME = "business.db"
    SCHEMA = ""
    SECTIONS = {}
    METRICS = []
    DISPLAY_SQL = {}

    def __init__(self):
        super().__init__()
        self.title(self.APP_TITLE)
        self.geometry("1320x800")
        self.minsize(1050, 680)
        self.configure(bg=BG)
        self.db_path = Path(__file__).with_name(self.DB_NAME)
        self.db = sqlite3.connect(self.db_path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript(self.SCHEMA)
        self.db.commit()
        self.trees, self.searchvars, self.cards = {}, {}, {}
        self.style()
        self.build()
        self.refresh_all()
        self.protocol("WM_DELETE_WINDOW", self.close)

    def style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("Treeview", rowheight=29, font=("Segoe UI", 9),
                    background="white", fieldbackground="white")
        s.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"),
                    background="#e8eef6", foreground=NAVY)
        s.configure("TNotebook", background=BG, borderwidth=0)
        s.configure("TNotebook.Tab", padding=(12, 8), font=("Segoe UI", 9, "bold"))
        s.configure("TButton", padding=6, font=("Segoe UI", 9))

    def build(self):
        header = tk.Frame(self, bg=NAVY, height=86)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text=self.APP_TITLE, bg=NAVY, fg="white",
                 font=("Segoe UI", 20, "bold")).pack(anchor="w", padx=24, pady=(13, 0))
        tk.Label(header, text=self.SUBTITLE, bg=NAVY, fg="#cbd8e8",
                 font=("Segoe UI", 9)).pack(anchor="w", padx=26)
        dash = tk.Frame(self, bg=BG)
        dash.pack(fill="x", padx=16, pady=12)
        for title, key, query in self.METRICS:
            card = tk.Frame(dash, bg="white", padx=14, pady=10,
                            highlightbackground="#e0e7ef", highlightthickness=1)
            card.pack(side="left", fill="x", expand=True, padx=4)
            tk.Label(card, text=title, bg="white", fg="#66758a",
                     font=("Segoe UI", 9)).pack(anchor="w")
            val = tk.Label(card, text="0", bg="white", fg=NAVY,
                           font=("Segoe UI", 18, "bold"))
            val.pack(anchor="w")
            self.cards[key] = (val, query)
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=16, pady=(0, 14))
        for key, spec in self.SECTIONS.items():
            frame = tk.Frame(self.tabs, bg=BG)
            self.tabs.add(frame, text=spec["label"])
            self.build_section(key, frame, spec)

    def build_section(self, key, frame, spec):
        top = tk.Frame(frame, bg=BG)
        top.pack(fill="x", pady=(8, 10))
        tk.Label(top, text=spec["label"], bg=BG, fg=NAVY,
                 font=("Segoe UI", 14, "bold")).pack(side="left")
        actions = tk.Frame(top, bg=BG)
        actions.pack(side="right")
        for title, color, command in [
            ("+ Add New", GREEN, lambda k=key: self.add_record(k)),
            ("Edit Selected", BLUE, lambda k=key: self.edit_record(k)),
            ("Delete", RED, lambda k=key: self.delete_record(k)),
            ("Export CSV", "#53657d", lambda k=key: self.export_csv(k))
        ]:
            tk.Button(actions, text=title, command=command, bg=color, fg="white",
                      relief="flat", padx=10, pady=6).pack(side="left", padx=3)
        search = tk.Frame(frame, bg="white", padx=10, pady=8)
        search.pack(fill="x", pady=(0, 7))
        tk.Label(search, text="Search", bg="white", fg="#53657d").pack(side="left")
        var = tk.StringVar()
        ttk.Entry(search, textvariable=var, width=38).pack(side="left", padx=10)
        var.trace_add("write", lambda *_a, k=key: self.populate(k))
        tree = ttk.Treeview(frame, columns=spec["columns"], show="headings")
        labels = spec.get("labels", {})
        for col in spec["columns"]:
            tree.heading(col, text=labels.get(col, col.replace("_", " ").title()))
            tree.column(col, width=145, minwidth=90, anchor="w")
        sy = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        sx = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        tree.pack(side="top", fill="both", expand=True)
        sx.pack(side="bottom", fill="x")
        sy.pack(side="right", fill="y")
        self.trees[key], self.searchvars[key] = tree, var

    def get_rows(self, key):
        if key in self.DISPLAY_SQL:
            return self.db.execute(self.DISPLAY_SQL[key]).fetchall()
        spec = self.SECTIONS[key]
        return self.db.execute(
            f"SELECT id,{','.join(spec['columns'])} FROM {spec['table']} ORDER BY id DESC"
        ).fetchall()

    def populate(self, key):
        tree = self.trees[key]
        tree.delete(*tree.get_children())
        query = self.searchvars[key].get().strip().lower()
        for row in self.get_rows(key):
            vals = [row[c] if c in row.keys() and row[c] is not None else ""
                    for c in self.SECTIONS[key]["columns"]]
            if not query or query in " ".join(map(str, vals)).lower():
                tree.insert("", "end", iid=str(row["id"]), values=vals)

    def combo_items(self, source):
        cfg = self.COMBOS[source]
        rows = self.db.execute(cfg["sql"]).fetchall()
        return [(cfg["format"](r), r["id"]) for r in rows]

    def fields_dialog(self, key, record=None):
        spec = self.SECTIONS[key]
        dlg = tk.Toplevel(self)
        dlg.title(("Edit " if record else "Add ") + spec["label"])
        dlg.geometry("540x680")
        dlg.minsize(470, 480)
        dlg.transient(self)
        dlg.grab_set()
        outer = tk.Frame(dlg, bg="white")
        outer.pack(fill="both", expand=True)
        canvas = tk.Canvas(outer, bg="white", highlightthickness=0)
        scroll = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        body = tk.Frame(canvas, bg="white", padx=22, pady=16)
        window = canvas.create_window((0, 0), window=body, anchor="nw")
        body.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(window, width=e.width))
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        widgets, maps = {}, {}

        for field in spec["fields"]:
            name, label, kind, default = field
            tk.Label(body, text=label, bg="white", fg="#26384f",
                     font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(9, 3))
            current = record[name] if record and name in record.keys() and record[name] is not None else default
            if kind.startswith("combo:"):
                source = kind.split(":", 1)[1]
                options = self.combo_items(source)
                cb = ttk.Combobox(body, values=[x[0] for x in options], state="readonly")
                mapping = {display: value for display, value in options}
                selected = next((display for display, value in options if str(value) == str(current)), "")
                cb.set(selected)
                cb.pack(fill="x", ipady=4)
                widgets[name], maps[name] = cb, mapping
            elif kind.startswith("choice:"):
                values = kind.split(":", 1)[1].split("|")
                cb = ttk.Combobox(body, values=values, state="readonly")
                cb.set(str(current) if str(current) in values else values[0])
                cb.pack(fill="x", ipady=4)
                widgets[name] = cb
            else:
                ent = ttk.Entry(body)
                ent.pack(fill="x", ipady=5)
                ent.insert(0, str(current))
                widgets[name] = ent

        self.bind_form_events(key, widgets, maps)

        def save():
            data = {}
            try:
                for name, label, kind, default in spec["fields"]:
                    raw = widgets[name].get().strip()
                    data[name] = maps[name].get(raw) if kind.startswith("combo:") else raw
                missing = [f for f in spec.get("required", []) if data.get(f) in (None, "")]
                if missing:
                    raise ValueError("Please fill required fields: " + ", ".join(missing))
                for name, label, kind, default in spec["fields"]:
                    if kind in ("number", "integer"):
                        value = float(data[name] or 0)
                        if value < 0:
                            raise ValueError(label + " cannot be negative.")
                        if kind == "integer" and not value.is_integer():
                            raise ValueError(label + " must be a whole number.")
                        data[name] = int(value) if kind == "integer" else value
                self.prepare_record(key, data, record["id"] if record else None)
                self.db.execute("BEGIN")
                self.save_record(key, data, record)
                self.db.commit()
                dlg.destroy()
                self.refresh_all()
            except (ValueError, sqlite3.Error) as exc:
                self.db.rollback()
                messagebox.showerror("Save Error", str(exc), parent=dlg)
            except Exception as exc:
                self.db.rollback()
                messagebox.showerror("Unexpected Error", str(exc), parent=dlg)

        tk.Button(body, text="Save Record", command=save, bg=GREEN, fg="white",
                  relief="flat", font=("Segoe UI", 10, "bold"),
                  padx=20, pady=9).pack(pady=22)

    def bind_form_events(self, key, widgets, maps):
        pass

    def prepare_record(self, key, data, record_id):
        pass

    def save_record(self, key, data, record):
        table = self.SECTIONS[key]["table"]
        if record:
            self.db.execute(
                f"UPDATE {table} SET " + ",".join(f"{c}=?" for c in data) + " WHERE id=?",
                list(data.values()) + [record["id"]]
            )
        else:
            cols = list(data)
            self.db.execute(
                f"INSERT INTO {table} ({','.join(cols)}) VALUES ({','.join('?' for _ in cols)})",
                list(data.values())
            )

    def add_record(self, key):
        self.fields_dialog(key)

    def selected_record(self, key):
        selected = self.trees[key].selection()
        if not selected:
            messagebox.showinfo("Select Record", "Please select a record first.", parent=self)
            return None
        return self.db.execute(
            f"SELECT * FROM {self.SECTIONS[key]['table']} WHERE id=?", (int(selected[0]),)
        ).fetchone()

    def edit_record(self, key):
        row = self.selected_record(key)
        if row:
            self.fields_dialog(key, row)

    def delete_record(self, key):
        row = self.selected_record(key)
        if not row or not messagebox.askyesno("Confirm Delete", "Delete selected record?", parent=self):
            return
        try:
            self.before_delete(key, row)
            self.db.execute(f"DELETE FROM {self.SECTIONS[key]['table']} WHERE id=?", (row["id"],))
            self.db.commit()
            self.refresh_all()
        except sqlite3.Error as exc:
            self.db.rollback()
            messagebox.showerror("Delete Error", str(exc), parent=self)
        except ValueError as exc:
            self.db.rollback()
            messagebox.showwarning("Cannot Delete", str(exc), parent=self)

    def before_delete(self, key, row):
        pass

    def export_csv(self, key):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", initialfile=key + ".csv",
            filetypes=[("CSV files", "*.csv")]
        )
        if not path:
            return
        try:
            rows = self.get_rows(key)
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(self.SECTIONS[key]["columns"])
                for row in rows:
                    writer.writerow([row[c] if c in row.keys() else "" for c in self.SECTIONS[key]["columns"]])
            messagebox.showinfo("Export", "CSV exported successfully.", parent=self)
        except Exception as exc:
            messagebox.showerror("Export Error", str(exc), parent=self)

    def refresh_all(self):
        for key in self.SECTIONS:
            self.populate(key)
        for key, (label, sql) in self.cards.items():
            value = self.db.execute(sql).fetchone()[0]
            label.config(text=str(value))

    def close(self):
        self.db.close()
        self.destroy()
