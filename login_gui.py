# login_gui.py
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import json
import os
import subprocess
from PIL import Image, ImageTk

# ------------------------- FILES -------------------------
CREDENTIALS_FILE = "data/credentials.json"

# ------------------------- SETUP -------------------------
def setup_accounts():
    os.makedirs("data", exist_ok=True)
    creds = {}
    if os.path.exists(CREDENTIALS_FILE):
        with open(CREDENTIALS_FILE, "r") as f:
            try:
                creds = json.load(f)
            except:
                creds = {}
    # Ensure admin exists
    if "admin" not in creds:
        creds["admin"] = {"username": "admin", "password": "1234"}
    # Ensure users list exists
    if "users" not in creds:
        creds["users"] = [
            {"username": "user1", "password": "0000"},
            {"username": "user2", "password": "1111"}
        ]
    with open(CREDENTIALS_FILE, "w") as f:
        json.dump(creds, f, indent=4)

# ------------------------- ADMIN DASHBOARD -------------------------
def read_votes_csv():
    import csv
    votes = {}
    try:
        with open("data/Votes.csv", "r") as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                party = row['VOTE']
                votes[party] = votes.get(party, 0) + 1
    except FileNotFoundError:
        print("Votes CSV not found, initializing empty votes.")
    return votes

def show_vote_results():
    votes = read_votes_csv()
    total_votes = sum(votes.values()) or 1  # avoid div by zero

    result_win = tk.Toplevel()
    result_win.title("Admin Dashboard - Voting Results")
    result_win.geometry("400x350")

    tk.Label(result_win, text="Voting Results", font=("Helvetica", 16, "bold")).pack(pady=10)

    for party, count in votes.items():
        percent = (count / total_votes) * 100
        frame = tk.Frame(result_win)
        frame.pack(fill="x", padx=20, pady=5)

        tk.Label(frame, text=f"{party}: {count} votes ({percent:.1f}%)", font=("Helvetica", 12)).pack(anchor="w")
        bar = ttk.Progressbar(frame, length=250, value=percent)
        bar.pack(anchor="w", pady=2)

    def reset_votes():
        import csv
        with open("data/Votes.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(['NAME','VOTE','DATE','TIME'])
        messagebox.showinfo("Reset", "All votes have been reset ✅")
        result_win.destroy()
        show_vote_results()

    tk.Button(result_win, text="Reset Votes", bg="#f87171", fg="white",
              font=("Helvetica", 12), command=reset_votes).pack(pady=15)

# ------------------------- LOGIN -------------------------
def verify_login(role, username, password, root):
    try:
        with open(CREDENTIALS_FILE, "r") as f:
            creds = json.load(f)
    except FileNotFoundError:
        messagebox.showerror("Error", "No accounts found.")
        return False

    if role == "admin":
        if username == creds["admin"]["username"] and password == creds["admin"]["password"]:
            root.destroy()
            show_vote_results()  # Admin sees dashboard
            return True
    else:
        for user in creds["users"]:
            if user.get("username") == username and user.get("password") == password:
                root.destroy()
                subprocess.Popen(["python", "give_vote.py"])
                return True

    messagebox.showerror("Login Failed", "Invalid credentials ❌")
    return False

# ------------------------- ADMIN FUNCTIONS -------------------------
def change_admin_password():
    try:
        with open(CREDENTIALS_FILE, "r") as f:
            creds = json.load(f)
    except FileNotFoundError:
        messagebox.showerror("Error", "No accounts found.")
        return

    old_pass = simpledialog.askstring("Old Password", "Enter current admin password:", show="*")
    if old_pass != creds["admin"]["password"]:
        messagebox.showerror("Error", "Incorrect current password ❌")
        return

    new_pass = simpledialog.askstring("New Password", "Enter new password:", show="*")
    confirm_pass = simpledialog.askstring("Confirm Password", "Re-enter new password:", show="*")

    if new_pass == confirm_pass:
        creds["admin"]["password"] = new_pass
        with open(CREDENTIALS_FILE, "w") as f:
            json.dump(creds, f, indent=4)
        messagebox.showinfo("Success", "Password changed successfully ✅")
    else:
        messagebox.showerror("Error", "Passwords do not match ❌")

def add_new_user():
    try:
        with open(CREDENTIALS_FILE, "r") as f:
            creds = json.load(f)
    except FileNotFoundError:
        messagebox.showerror("Error", "No accounts found.")
        return

    username = simpledialog.askstring("Add User", "Enter new username:")
    password = simpledialog.askstring("Add User", "Enter new password:", show="*")

    if not username or not password:
        messagebox.showwarning("Warning", "Both fields required!")
        return

    for u in creds["users"]:
        if u["username"] == username:
            messagebox.showerror("Error", "Username already exists!")
            return

    creds["users"].append({"username": username, "password": password})
    with open(CREDENTIALS_FILE, "w") as f:
        json.dump(creds, f, indent=4)

    messagebox.showinfo("Success", f"User '{username}' added successfully ✅")

# ------------------------- LOGIN WINDOW -------------------------
def login_window():
    setup_accounts()

    root = tk.Tk()
    root.title("Online Voting System Login")

    # ================= FULLSCREEN MODE =================
    root.attributes("-fullscreen", True)
    root.bind("<Escape>", lambda e: root.destroy())  # press ESC to exit fullscreen
    # ===================================================

    # Background
    if os.path.exists("background1.png"):
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        bg_image = Image.open("background1.png").resize((screen_width, screen_height))
        bg_photo = ImageTk.PhotoImage(bg_image)
        bg_label = tk.Label(root, image=bg_photo)
        bg_label.image = bg_photo
        bg_label.place(x=0, y=0, relwidth=1, relheight=1)
    else:
        root.configure(bg="#e9eff1")

    # Title
    title = tk.Label(root, text="Face Recognition Voting System",
                     font=("Helvetica", 26, "bold"), bg="#dbeafe", fg="#1e3a8a", pady=20)
    title.place(relx=0.5, rely=0.1, anchor="center")

    # Role selection
    role_var = tk.StringVar(value="user")
    tk.Radiobutton(root, text="Admin", variable=role_var, value="admin", bg="#dbeafe", font=("Helvetica", 14)).place(relx=0.43, rely=0.25)
    tk.Radiobutton(root, text="User", variable=role_var, value="user", bg="#dbeafe", font=("Helvetica", 14)).place(relx=0.53, rely=0.25)

    # Username & Password
    tk.Label(root, text="Username:", bg="#dbeafe", font=("Helvetica", 14)).place(relx=0.38, rely=0.35)
    username_entry = tk.Entry(root, width=25, font=("Helvetica", 14))
    username_entry.place(relx=0.49, rely=0.35)

    tk.Label(root, text="Password:", bg="#dbeafe", font=("Helvetica", 14)).place(relx=0.38, rely=0.42)
    password_entry = tk.Entry(root, width=25, font=("Helvetica", 14), show="*")
    password_entry.place(relx=0.49, rely=0.42)

    # Login button
    def on_login():
        role = role_var.get()
        username = username_entry.get()
        password = password_entry.get()
        verify_login(role, username, password, root)

    tk.Button(root, text="Login", command=on_login, bg="#2563eb", fg="white",
              font=("Helvetica", 14), width=14).place(relx=0.46, rely=0.50)

    tk.Button(root, text="Change Admin Password", command=change_admin_password,
               bg="#10b981", fg="white", font=("Helvetica", 14), width=22).place(relx=0.42, rely=0.60)

    tk.Button(root, text="Add New User", command=add_new_user,
               bg="#f59e0b", fg="white", font=("Helvetica", 14), width=18).place(relx=0.45, rely=0.68)

    root.mainloop()

if __name__ == "__main__":
    login_window()
