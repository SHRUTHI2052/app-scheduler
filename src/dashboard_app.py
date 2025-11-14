import ttkbootstrap as tb
from ttkbootstrap.constants import *
from ttkbootstrap.dialogs import Messagebox
from tkinter import simpledialog, StringVar
import tkinter as tk
import calendar
import uuid
import pandas as pd

from .utils import load_schedule_df, save_schedule_df, parse_local
from .job_runner import JobRunner


LAW_MESSAGES = [
    "Your court hearing is scheduled. Please be present on time.",
    "This is a legal notice reminder. Kindly review the details.",
    "Please submit the required legal documents at the earliest.",
    "Your case update is available. Contact your legal advisor.",
    "Reminder: Deadline for legal documentation submission is today.",
]


# ================================================================
# MAIN DASHBOARD UI (White & Navy)
# ================================================================
class DashboardApp(tb.Window):
    def __init__(self):
        super().__init__(
            title="WhatsApp Scheduler — White & Navy UI",
            themename="flatly",
            size=(1000, 620)
        )

        self.runner = JobRunner()
        self._build_ui()
        self._refresh_table()

    # -------------------------------------------------------------
    def _build_ui(self):
        header = tb.Frame(self, padding=12)
        header.pack(fill="x")

        tb.Label(
            header,
            text="Legal WhatsApp Scheduler",
            font=("Segoe UI", 16, "bold"),
            bootstyle="primary"
        ).pack(side="left")

        self.start_btn = tb.Button(
            header, text="Start Scheduler",
            bootstyle="success", command=self._toggle_runner
        )
        self.start_btn.pack(side="right")

        card = tb.Frame(self, padding=12, bootstyle="light")
        card.pack(fill="both", expand=True, padx=12, pady=8)

        ctrl = tb.Frame(card)
        ctrl.pack(fill="x", pady=6)

        tb.Button(ctrl, text="Add", bootstyle="secondary", command=self._add).pack(side="left", padx=6)
        tb.Button(ctrl, text="Edit", bootstyle="secondary", command=self._edit).pack(side="left", padx=6)
        tb.Button(ctrl, text="Delete", bootstyle="danger", command=self._delete).pack(side="left", padx=6)

        cols = ("id", "name", "phone", "message", "datetime", "enabled")
        self.tree = tb.Treeview(card, columns=cols, show="headings", height=20)

        for c in cols:
            self.tree.heading(c, text=c.title())
            self.tree.column(c, width=150 if c != "message" else 380, anchor="w")

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda e: self._edit())

    # -------------------------------------------------------------
    def _refresh_table(self):
        self.tree.delete(*self.tree.get_children())
        df = load_schedule_df()

        for _, r in df.iterrows():
            self.tree.insert(
                "",
                "end",
                values=(
                    r["id"], r["name"], r["phone"],
                    r["message"], r["datetime"], r["enabled"]
                )
            )

        self.start_btn.configure(
            text="Stop Scheduler" if self.runner.is_running() else "Start Scheduler"
        )

        self.after(2000, self._refresh_table)

    # -------------------------------------------------------------
    def _add(self):
        popup = EntryDialog(self, "Add Schedule")
        result = getattr(popup, "result", None)
        if not result:
            return

        df = load_schedule_df()
        new = result
        new["id"] = str(uuid.uuid4())[:8]

        df = pd.concat([df, pd.DataFrame([new])], ignore_index=True)
        save_schedule_df(df)

    # -------------------------------------------------------------
    def _edit(self):
        sel = self.tree.selection()
        if not sel:
            Messagebox.show_info("Select a row to edit")
            return

        row_id = self.tree.item(sel[0], "values")[0]
        df = load_schedule_df()
        row = df[df["id"] == row_id].iloc[0].to_dict()

        popup = EntryDialog(self, "Edit Schedule", initial=row)
        result = getattr(popup, "result", None)
        if not result:
            return

        df.loc[
            df["id"] == row_id,
            ["name", "phone", "message", "datetime", "enabled"]
        ] = [
            result["name"],
            result["phone"],
            result["message"],
            result["datetime"],
            result["enabled"]
        ]
        save_schedule_df(df)

    # -------------------------------------------------------------
    def _delete(self):
        sel = self.tree.selection()
        if not sel:
            Messagebox.show_info("Select a row to delete")
            return

        if not Messagebox.yesno("Confirm Delete", "Are you sure?"):
            return

        row_id = self.tree.item(sel[0], "values")[0]
        df = load_schedule_df()
        df = df[df["id"] != row_id]

        save_schedule_df(df)

    # -------------------------------------------------------------
    def _toggle_runner(self):
        if self.runner.is_running():
            self.runner.stop()
        else:
            self.runner.start()

        self.start_btn.configure(
            text="Stop Scheduler" if self.runner.is_running() else "Start Scheduler"
        )


# ================================================================
# ENTRY POPUP WITH CUSTOM CALENDAR + VALIDATION
# ================================================================
class EntryDialog(simpledialog.Dialog):

    def __init__(self, parent, title=None, initial=None):
        self.initial = initial or {}
        self.date_var = StringVar()
        super().__init__(parent, title)

    # -------------------------------------------------------------
    def buttonbox(self):
        box = tk.Frame(self)
        tk.Button(box, text="Save", bg="#198754", fg="white",
                  width=10, command=self.ok).pack(side="left", padx=8, pady=10)
        tk.Button(box, text="Cancel", bg="#dc3545", fg="white",
                  width=10, command=self.cancel).pack(side="left", padx=8, pady=10)
        self.bind("<Escape>", self.cancel)
        box.pack()

    # -------------------------------------------------------------
    def body(self, master):
        tb.Label(master, text="Name").grid(row=0, column=0, sticky="w")
        self.name = tb.Entry(master)
        self.name.grid(row=0, column=1, sticky="ew")

        tb.Label(master, text="Phone (without +91)").grid(row=1, column=0, sticky="w")
        self.phone = tb.Entry(master)
        self.phone.grid(row=1, column=1, sticky="ew")

        tb.Label(master, text="Message").grid(row=2, column=0, sticky="w")
        self.msg = tb.Combobox(master, values=LAW_MESSAGES, width=50)
        self.msg.grid(row=2, column=1, sticky="ew")

        # DATE SECTION ----------------------------------------------------
        tb.Label(master, text="Date").grid(row=3, column=0, sticky="nw")

        date_frame = tk.Frame(master)
        date_frame.grid(row=3, column=1, sticky="w")

        self.date_entry = tb.Entry(date_frame, textvariable=self.date_var, width=20)
        self.date_entry.pack(side="left")

        tk.Button(
            date_frame, text="Pick Date",
            bg="#0d6efd", fg="white",
            command=self.open_calendar
        ).pack(side="left", padx=8)

        # TIME ------------------------------------------------------------
        tb.Label(master, text="Hour").grid(row=4, column=0, sticky="w")
        self.hour = tb.Spinbox(master, from_=0, to=23, width=5)
        self.hour.grid(row=4, column=1, sticky="w")

        tb.Label(master, text="Minute").grid(row=5, column=0, sticky="w")
        self.minute = tb.Spinbox(master, from_=0, to=59, width=5)
        self.minute.grid(row=5, column=1, sticky="w")

        # ENABLED ---------------------------------------------------------
        tb.Label(master, text="Enabled").grid(row=6, column=0, sticky="w")
        self.enabled = tb.Combobox(master, values=["True", "False"])
        self.enabled.grid(row=6, column=1, sticky="ew")

        # LOAD DATA IF EDITING -------------------------------------------
        if self.initial:
            self.name.insert(0, self.initial["name"])
            self.phone.insert(0, str(self.initial["phone"]).replace("+91", ""))
            self.msg.set(self.initial["message"])
            self.enabled.set(self.initial["enabled"])

            dt = parse_local(self.initial["datetime"])
            self.date_var.set(dt.strftime("%Y-%m-%d"))
            self.hour.set(dt.hour)
            self.minute.set(dt.minute)
        else:
            self.enabled.set("True")

        return self.name

    # -------------------------------------------------------------
    # CUSTOM CALENDAR (NO tkcalendar)
    # -------------------------------------------------------------
    def open_calendar(self):
        win = tk.Toplevel(self)
        win.title("Select Date")
        win.grab_set()

        import datetime
        today = datetime.date.today()
        year, month = today.year, today.month

        tk.Label(
            win,
            text=f"{calendar.month_name[month]} {year}",
            font=("Segoe UI", 12, "bold")
        ).pack()

        frame = tk.Frame(win)
        frame.pack(pady=5)

        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

        for i, d in enumerate(days):
            tk.Label(frame, text=d, width=5).grid(row=0, column=i)

        month_cal = calendar.monthcalendar(year, month)

        for r, week in enumerate(month_cal, start=1):
            for c, day in enumerate(week):
                if day == 0:
                    tk.Label(frame, text="", width=5).grid(row=r, column=c)
                else:
                    def pick(d=day):
                        self.date_var.set(f"{year}-{month:02d}-{d:02d}")
                        win.destroy()

                    tk.Button(frame, text=str(day), width=5, command=pick).grid(row=r, column=c)

    # -------------------------------------------------------------
    # VALIDATION (MOST IMPORTANT)
    # -------------------------------------------------------------
    def validate(self):
        # PHONE CHECK
        phone = self.phone.get().strip()
        if not phone:
            Messagebox.show_error("Phone number is required.")
            return False
        if not phone.isdigit():
            Messagebox.show_error("Phone must contain digits only.")
            return False

        # DATE CHECK
        if not self.date_var.get().strip():
            Messagebox.show_error("Please select a date.")
            return False

        # TIME CHECK
        try:
            hour = int(self.hour.get())
            minute = int(self.minute.get())
        except:
            Messagebox.show_error(
                "Invalid time.\n\n"
                "Correct format:\n"
                "- Hour: 00 to 23\n"
                "- Minute: 00 to 59"
            )
            return False

        if not (0 <= hour <= 23):
            Messagebox.show_error("Hour must be between 00 and 23.")
            return False

        if not (0 <= minute <= 59):
            Messagebox.show_error("Minute must be between 00 and 59.")
            return False

        return True

    # -------------------------------------------------------------
    def apply(self):
        date = self.date_var.get()
        hour = int(self.hour.get())
        minute = int(self.minute.get())

        self.result = {
            "name": self.name.get().strip(),
            "phone": f"+91{self.phone.get().strip()}",
            "message": self.msg.get().strip(),
            "datetime": f"{date} {hour:02d}:{minute:02d}",
            "enabled": self.enabled.get(),
        }


# ================================================================
if __name__ == "__main__":
    app = DashboardApp()
    app.mainloop()
