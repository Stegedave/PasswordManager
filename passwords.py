import sqlite3
from cryptography.fernet import Fernet

# creating encryption logic
class CryptoManager:

    def __init__(self, key=None):
        if key is None:
            key = Fernet.generate_key()
        self.key = key
        self.cipher = Fernet(self.key)
    
    # encryption method
    def encrypt(self, text):
        return self.cipher.encrypt(text.encode()).decode()
    
    # decryption method
    def decrypt(self, token):
        return self.cipher.decrypt(token.encode()).decode()

# making key persistent
def load_key(filename="key.key"):
    try:
        with open(filename, 'rb') as file:
            return file.read()
    except FileNotFoundError:
        key = Fernet.generate_key()
        with open(filename, 'wb') as file:
            file.write(key)
        return key

# creating database logic
class DatabaseManager:

    def __init__(self, db_name='passwords.db'):
        self.conn = sqlite3.connect(db_name)
        self.cursor  = self.conn.cursor()
        self.setup()

    # create table if it does not exist
    def setup(self):
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS credentials (
            id INTEGER PRIMARY KEY,
            site TEXT,
            username TEXT,
            password TEXT
        )''')
        self.conn.commit()
    
    # add credentials
    def add_credentials(self, site, username, password):
        self.cursor.execute(''' INSERT INTO credentials (site, username, password) 
        VALUES (?,?,?)''', (site, username, password))
        self.conn.commit()

    # delete credential by entry ID
    def delete_credential(self, entry_id):
        self.cursor.execute('''DELETE FROM credentials WHERE id = ?''', (entry_id,))
        self.conn.commit()
        return self.cursor.rowcount # tells how many rows were affected
    
    # retrieve passwords by site
    def get_by_site(self, site):
        self.cursor.execute('''
        SELECT id, username, password FROM credentials WHERE site = ?''', (site,))
        return self.cursor.fetchall()
    
    # fetch all record
    def get_all(self):
        self.cursor.execute("SELECT id, site, username, password FROM credentials")
        return self.cursor.fetchall()
    
# password manager logic
class PasswordManager:

    def __init__(self):
        self.db = DatabaseManager()
        key = load_key()
        self.crypto = CryptoManager(key)
    
    # add a password
    def add(self, site, username, password):
        encrypted_password = self.crypto.encrypt(password)
        self.db.add_credentials(site.lower(), username, encrypted_password)
    
    # remove a password
    def delete(self, entry_id):
        confirm = input(f'Are you sure you want to delete the entry ID {entry_id} (y / n)? > ').strip().lower()
        if confirm == 'y':
            deleted = self.db.delete_credential(entry_id)
            if deleted:
                print('!! DELETED !!')
            else:
                print('NO ENTRY DELETED')
        else:
            print("Cancelled")

    # lookup by site
    def lookup(self, site):
        results = self.db.get_by_site(site.lower())
        for entry_id, user, pwd in results:
            password = self.crypto.decrypt(pwd)
            print(f'{entry_id} | {user} | {password}')
        if not results:
            print('No entries found.')
            return
    
    # get all passwords
    def get_all(self):
        results = self.db.get_all()
        for entry_id, site, user, pwd in results:
            password = self.crypto.decrypt(pwd)
            print(f"{entry_id} | {site} | {user} | {password}")

# wrapping into cli 
def main():

    # initiating passwordmanager class
    pm = PasswordManager()

    while True:
        print("\n=========== Welcome To Your Own Private Password Manager =========== ")
        print("1. Add password")
        print("2. Lookup by site")
        print("3. Show all")
        print("4. Delete entry")
        print("5. Exit")

        choice = input("> ").strip()

        if choice == '1':
            site = input("Site: ")
            username = input("Username: ")
            password = input("Password: ")
            pm.add(site, username, password)

        elif choice == '2':
            site = input('Enter site to search for credetials: ')
            pm.lookup(site)
        
        elif choice == "3":
            pm.get_all()
        
        elif choice == "4":
            entry_id = input("Entry ID to delete: ")
            if entry_id.isdigit():
                pm.delete(int(entry_id))
            else:
                print("Invalid ID")
        
        elif choice == "5":
            print("Goodbye.")
            break

        else:
            print('Invalid option.')
        
if __name__ == "__main__":
    main()