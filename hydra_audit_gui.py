import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import hashlib

# ---------------------------
# HASH FUNCTION
# ---------------------------
def md5_hash(word: str) -> str:
    return hashlib.md5(word.encode()).hexdigest()

# ---------------------------
# PASSWORD STRENGTH
# ---------------------------
def check_strength(password: str) -> str:
    score = 0

    if len(password) >= 12:
        score += 1
    if any(c.islower() for c in password):
        score += 1
    if any(c.isupper() for c in password):
        score += 1
    if any(c.isdigit() for c in password):
        score += 1
    if any(c in "!@#$%^&*()-_=+[]{};:,.<>?/" for c in password):
        score += 1

    if score <= 1:
        return "VERY WEAK"
    elif score == 2:
        return "WEAK"
    elif score == 3:
        return "MEDIUM"
    elif score == 4:
        return "STRONG"
    else:
        return "VERY STRONG"

# ---------------------------
# LOADERS
# ---------------------------
def load_users(path: str):
    users = {}
    with open(path, "r") as f:
        for line in f:
            if "," in line:
                user, h = line.strip().split(",", 1)
                users[user] = h
    return users

def load_wordlist(path: str):
    with open(path, "r") as f:
        return [w.strip() for w in f.readlines()]

# ---------------------------
# CRACKING
# ---------------------------
def crack_hashes(users, wordlist):
    cracked = {}
    for username, hash_value in users.items():
        found = None
        for word in wordlist:
            if md5_hash(word) == hash_value:
                found = word
                break
        cracked[username] = found
    return cracked


# -------------------------------------------------------
# GUI — HYDRA STYLE
# -------------------------------------------------------

class HydraGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("HYDRA PASSWORD AUDIT SYSTEM")
        self.root.geometry("900x600")
        self.root.configure(bg="black")

        # ---- TITLE ----
        title = tk.Label(
            root,
            text="HYDRA PASSWORD AUDIT SYSTEM",
            font=("Consolas", 24, "bold"),
            fg="#00ff00",
            bg="black"
        )
        title.pack(pady=10)

        # ---- FILE SELECTION FRAME ----
        frame = tk.Frame(root, bg="black")
        frame.pack(pady=10)

        # user file
        self.user_path = tk.StringVar()
        tk.Entry(frame, textvariable=self.user_path, width=50, fg="#00ff00", bg="black", insertbackground="white").grid(row=0, column=0, padx=5)
        tk.Button(frame, text="Users File", command=self.load_users_file, fg="black").grid(row=0, column=1, padx=5)

        # wordlist
        self.wordlist_path = tk.StringVar()
        tk.Entry(frame, textvariable=self.wordlist_path, width=50, fg="#00ff00", bg="black", insertbackground="white").grid(row=1, column=0, padx=5)
        tk.Button(frame, text="Wordlist File", command=self.load_wordlist_file, fg="black").grid(row=1, column=1, padx=5)

        # ---- RUN BUTTON ----
        tk.Button(
            root,
            text="START AUDIT",
            command=self.run_audit,
            font=("Consolas", 16),
            fg="black",
            bg="#00ff00",
            activebackground="#00aa00"
        ).pack(pady=10)

        # ---- TERMINAL OUTPUT PANEL ----
        self.output = tk.Text(
            root,
            height=20,
            width=100,
            fg="#00ff00",
            bg="black",
            font=("Consolas", 12),
            insertbackground="white"
        )
        self.output.pack(pady=10)

    # --------------------------------------

    def load_users_file(self):
        path = filedialog.askopenfilename(title="Select user hash file")
        if path:
            self.user_path.set(path)

    def load_wordlist_file(self):
        path = filedialog.askopenfilename(title="Select wordlist")
        if path:
            self.wordlist_path.set(path)

    # --------------------------------------

    def log(self, text):
        self.output.insert(tk.END, text + "\n")
        self.output.see(tk.END)

    # --------------------------------------

    def run_audit(self):

        if not self.user_path.get() or not self.wordlist_path.get():
            messagebox.showerror("Error", "Missing file selection.")
            return

        try:
            users = load_users(self.user_path.get())
            wordlist = load_wordlist(self.wordlist_path.get())
        except:
            messagebox.showerror("Error", "Failed to load files.")
            return

        self.log(">>> Starting audit...")
        self.log(f"> Users loaded: {len(users)}")
        self.log(f"> Wordlist loaded: {len(wordlist)}")
        self.log("----------------------------------------------------")

        cracked = crack_hashes(users, wordlist)

        weak_count = 0
        cracked_count = 0

        for user, pwd in cracked.items():
            if pwd is None:
                self.log(f"{user}: NOT FOUND (likely strong)")
            else:
                cracked_count += 1
                strength = check_strength(pwd)

                if strength in ["VERY WEAK", "WEAK"]:
                    weak_count += 1

                self.log(f"{user}: FOUND → {pwd} | Strength: {strength}")

        self.log("\n==== SUMMARY ====")
        self.log(f"Total users: {len(users)}")
        self.log(f"Cracked passwords: {cracked_count}")
        self.log(f"Weak passwords: {weak_count}")
        self.log("Secure/Uncracked: {}".format(len(users) - cracked_count))
        self.log("====================\n")

# -------------------------------------------------------
# RUN UI
# -------------------------------------------------------

if __name__ == "__main__":
    root = tk.Tk()
    app = HydraGUI(root)
    root.mainloop()
