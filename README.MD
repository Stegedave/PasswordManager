# Local password manager using Python, SQLite, and Cryptography

 A simple **offline password manager** built in python that stores encrypted credentials locally using:
 - SQLite for storage
 - Fernet symmetric encryption (subject to change. pending more reseearch)
 - A CLI based interface for interaction

 This project is a way for me to practice using classes and potentially storing all my passwods locally.

 ## Features
 - Add credentials ( site, username, password)
 - Search credentials by site
 - view all stored credentials
 - delete entries by their ID
 - password encryption and decryption usign fernet (cryptoghraphy module)
 - simple command line interface

 ## How it works
 1. Passwords are encrypted before being stored in the database
 2. Encrypted passwords are saved in a local SQLite database
 3. Decrypted upon retrieval
 4. A local encryption key is loaded from 'key.key'

## Requirements
Python
Cryptography