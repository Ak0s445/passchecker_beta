import hashlib
import csv

# ---------------------------
# MD5 HASH FUNCTION
# ---------------------------
def md5_hash(word: str) -> str:
    return hashlib.md5(word.encode()).hexdigest()

# ---------------------------
# PASSWORD STRENGTH CHECKER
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
# LOAD USERS (USERNAME, HASH)
# ---------------------------
def load_users(path: str):
    users = {}
    with open(path, "r") as f:
        for line in f:
            if "," in line:
                user, h = line.strip().split(",", 1)
                users[user] = h
    return users

# ---------------------------
# LOAD WORDLIST
# ---------------------------
def load_wordlist(path: str):
    with open(path, "r") as f:
        return [w.strip() for w in f.readlines()]

# ---------------------------
# CRACK FUNCTION
# ---------------------------
def crack_hashes(users, wordlist):
    cracked = {}
    for username, hash_value in users.items():
        found = None
        for word in wordlist:
            if md5_hash(word) == hash_value:
                found = word
                break

        if found:
            cracked[username] = found
        else:
            cracked[username] = None

    return cracked

# ---------------------------
# REPORT GENERATOR
# ---------------------------
def generate_report(cracked):
    print("\n=== PASSWORD AUDIT REPORT ===\n")

    for user, pwd in cracked.items():
        if pwd is None:
            print(f"{user}: NOT FOUND (likely secure)")
        else:
            strength = check_strength(pwd)
            print(f"{user}: FOUND → {pwd}  | Strength: {strength}")

    # Summary
    weak = [u for u, p in cracked.items() if p and check_strength(p) in ["VERY WEAK", "WEAK"]]
    found = [u for u, p in cracked.items() if p]
    safe = [u for u, p in cracked.items() if p is None]

    print("\n=== SUMMARY ===")
    print(f"Total users: {len(cracked)}")
    print(f"Cracked passwords: {len(found)}")
    print(f"Weak passwords: {len(weak)}")
    print(f"Uncracked (likely strong): {len(safe)}")
    print("\n=============================\n")

# ---------------------------
# MAIN
# ---------------------------
def main():
    users = load_users("users.txt")
    wordlist = load_wordlist("wordlist.txt")

    cracked = crack_hashes(users, wordlist)

    generate_report(cracked)

if __name__ == "__main__":
    main()
