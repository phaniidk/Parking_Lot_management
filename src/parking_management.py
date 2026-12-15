import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime


# ---------------- DATABASE CONNECTION ---------------- #

def connect_db():
    return sqlite3.connect("database/parking_system.db")


def create_tables():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ParkingSlots (
            slot_id TEXT PRIMARY KEY,
            level INTEGER,
            available INTEGER
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Vehicles (
            vehicle_id TEXT PRIMARY KEY,
            reg_number TEXT NOT NULL,
            slot_id TEXT NOT NULL,
            entry_time TEXT NOT NULL,
            exit_time TEXT,
            fee REAL
        )
    """)

    conn.commit()

    # Add 50 parking slots if they are not already present.
    for i in range(1, 51):
        slot_id = "S" + str(i).zfill(3)
        level = (i - 1) // 10 + 1

        cursor.execute(
            "INSERT OR IGNORE INTO ParkingSlots VALUES (?, ?, 1)",
            (slot_id, level)
        )

    conn.commit()
    conn.close()


# ---------------- PARK VEHICLE ---------------- #

def park_vehicle():
    vehicle_id = vehicle_id_entry.get().strip()
    reg_number = reg_entry.get().strip().upper()

    if vehicle_id == "" or reg_number == "":
        messagebox.showerror("Error", "Please fill all fields.")
        return

    conn = connect_db()
    cursor = conn.cursor()

    # Check whether this vehicle is already parked.
    cursor.execute(
        "SELECT vehicle_id FROM Vehicles WHERE vehicle_id = ? AND exit_time IS NULL",
        (vehicle_id,)
    )

    if cursor.fetchone():
        messagebox.showerror("Error", "This vehicle is already parked.")
        conn.close()
        return

    # Find the first available parking slot.
    cursor.execute(
        "SELECT slot_id FROM ParkingSlots WHERE available = 1 ORDER BY slot_id LIMIT 1"
    )
    slot = cursor.fetchone()

    if slot:
        slot_id = slot[0]
        entry_time = datetime.now().isoformat(timespec="seconds")

        cursor.execute(
            """INSERT INTO Vehicles
               (vehicle_id, reg_number, slot_id, entry_time, exit_time, fee)
               VALUES (?, ?, ?, ?, NULL, NULL)""",
            (vehicle_id, reg_number, slot_id, entry_time)
        )

        cursor.execute(
            "UPDATE ParkingSlots SET available = 0 WHERE slot_id = ?",
            (slot_id,)
        )

        conn.commit()
        messagebox.showinfo("Success", "Vehicle parked at " + slot_id)
        refresh_slot_view()

    else:
        messagebox.showerror("Parking Full", "No parking slots are available.")

    conn.close()


# ---------------- REMOVE VEHICLE ---------------- #

def remove_vehicle():
    vehicle_id = vehicle_id_entry.get().strip()

    if vehicle_id == "":
        messagebox.showerror("Error", "Enter the Vehicle ID.")
        return

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        """SELECT slot_id, entry_time FROM Vehicles
           WHERE vehicle_id = ? AND exit_time IS NULL""",
        (vehicle_id,)
    )

    data = cursor.fetchone()

    if data:
        slot_id, entry_time_text = data
        exit_time = datetime.now()
        entry_time = datetime.fromisoformat(entry_time_text)

        # Calculate the parking duration in hours.
        duration = (exit_time - entry_time).total_seconds() / 3600

        # Minimum charge is one hour.
        hours = max(1, int(duration) + (1 if duration % 1 > 0 else 0))
        fee = round(hours * 20, 2)

        cursor.execute(
            "UPDATE Vehicles SET exit_time = ?, fee = ? WHERE vehicle_id = ? AND exit_time IS NULL",
            (exit_time.isoformat(timespec="seconds"), fee, vehicle_id)
        )

        cursor.execute(
            "UPDATE ParkingSlots SET available = 1 WHERE slot_id = ?",
            (slot_id,)
        )

        conn.commit()

        messagebox.showinfo(
            "Vehicle Exit",
            "Vehicle removed successfully!\n"
            + "Slot: " + slot_id + "\n"
            + "Duration charged: " + str(hours) + " hour(s)\n"
            + "Parking Fee: Rs. " + str(fee)
        )

        refresh_slot_view()

    else:
        messagebox.showerror("Error", "Active vehicle not found.")

    conn.close()


# ---------------- VIEW PARKING SLOTS ---------------- #

def refresh_slot_view():
    if not slot_tree.winfo_exists():
        return

    for item in slot_tree.get_children():
        slot_tree.delete(item)

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT slot_id, level, available FROM ParkingSlots ORDER BY slot_id")
    rows = cursor.fetchall()

    for row in rows:
        status = "Available" if row[2] == 1 else "Occupied"
        slot_tree.insert("", tk.END, values=(row[0], row[1], status))

    conn.close()


def view_slots():
    slot_window = tk.Toplevel(root)
    slot_window.title("Parking Slots")
    slot_window.geometry("430x500")

    global slot_tree

    slot_tree = ttk.Treeview(
        slot_window,
        columns=("Slot", "Level", "Status"),
        show="headings"
    )

    slot_tree.heading("Slot", text="Slot ID")
    slot_tree.heading("Level", text="Level")
    slot_tree.heading("Status", text="Status")

    slot_tree.column("Slot", width=120)
    slot_tree.column("Level", width=100)
    slot_tree.column("Status", width=150)

    slot_tree.pack(fill="both", expand=True, padx=10, pady=10)

    refresh_slot_view()


# ---------------- SEARCH VEHICLE ---------------- #

def search_vehicle():
    vehicle_id = vehicle_id_entry.get().strip()

    if vehicle_id == "":
        messagebox.showerror("Error", "Enter the Vehicle ID.")
        return

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        """SELECT vehicle_id, reg_number, slot_id, entry_time, exit_time, fee
           FROM Vehicles WHERE vehicle_id = ? ORDER BY entry_time DESC""",
        (vehicle_id,)
    )

    rows = cursor.fetchall()
    conn.close()

    if rows:
        details = ""

        for row in rows:
            status = "Currently Parked" if row[4] is None else "Exited"

            details += (
                "Vehicle ID: " + str(row[0]) + "\n"
                + "Registration: " + str(row[1]) + "\n"
                + "Slot: " + str(row[2]) + "\n"
                + "Entry: " + str(row[3]) + "\n"
                + "Exit: " + str(row[4] or "Not exited") + "\n"
                + "Status: " + status + "\n"
                + "Fee: " + str(row[5] if row[5] is not None else "Not calculated")
                + "\n\n"
            )

        messagebox.showinfo("Vehicle Details", details)

    else:
        messagebox.showerror("Not Found", "Vehicle not found.")


# ---------------- PARKING HISTORY ---------------- #

def view_history():
    history_window = tk.Toplevel(root)
    history_window.title("Parking History")
    history_window.geometry("850x400")

    columns = ("Vehicle ID", "Registration", "Slot", "Entry", "Exit", "Fee")

    tree = ttk.Treeview(history_window, columns=columns, show="headings")

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=125)

    tree.pack(fill="both", expand=True, padx=10, pady=10)

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        """SELECT vehicle_id, reg_number, slot_id, entry_time, exit_time, fee
           FROM Vehicles ORDER BY entry_time DESC"""
    )

    for row in cursor.fetchall():
        tree.insert("", tk.END, values=row)

    conn.close()


# ---------------- REVENUE SUMMARY ---------------- #

def show_revenue():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM Vehicles WHERE exit_time IS NULL")
    active_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM ParkingSlots WHERE available = 1")
    available_count = cursor.fetchone()[0]

    cursor.execute("SELECT COALESCE(SUM(fee), 0) FROM Vehicles")
    total_revenue = cursor.fetchone()[0]

    conn.close()

    messagebox.showinfo(
        "Parking Summary",
        "Currently parked vehicles: " + str(active_count)
        + "\nAvailable slots: " + str(available_count)
        + "\nTotal collected revenue: Rs. " + str(round(total_revenue, 2))
    )


# ---------------- MAIN GUI ---------------- #

create_tables()

root = tk.Tk()
root.title("Parking Lot Management System")
root.geometry("430x500")
root.resizable(False, False)

heading = tk.Label(
    root,
    text="Parking Lot Management System",
    font=("Arial", 16, "bold")
)
heading.pack(pady=15)

tk.Label(root, text="Vehicle ID").pack()
vehicle_id_entry = tk.Entry(root, width=30)
vehicle_id_entry.pack(pady=5)

tk.Label(root, text="Registration Number").pack()
reg_entry = tk.Entry(root, width=30)
reg_entry.pack(pady=5)

tk.Button(root, text="Park Vehicle", width=25, command=park_vehicle).pack(pady=6)
tk.Button(root, text="Remove Vehicle", width=25, command=remove_vehicle).pack(pady=6)
tk.Button(root, text="Search Vehicle", width=25, command=search_vehicle).pack(pady=6)
tk.Button(root, text="View Parking Slots", width=25, command=view_slots).pack(pady=6)
tk.Button(root, text="View Parking History", width=25, command=view_history).pack(pady=6)
tk.Button(root, text="Revenue Summary", width=25, command=show_revenue).pack(pady=6)

root.mainloop()
