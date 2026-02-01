import customtkinter
from PIL import Image
import os
from tkinter import messagebox # Error messages
# Libraries with crypto
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64

customtkinter.set_appearance_mode("system")

app = customtkinter.CTk()
app.title('Secret Notes')
app.geometry('650x700')
app.resizable(True, True)

try:
    my_image = customtkinter.CTkImage(light_image=Image.open("secretNotes.png"),
                                      dark_image=Image.open("secretNotes.png"),
                                      size=(90, 80))
    # --- Logo---
    image_label = customtkinter.CTkLabel(app, image=my_image, text="")
    image_label.pack(pady=15)
except FileNotFoundError:
    pass


my_label = customtkinter.CTkLabel(master=app, text="Secret Notes",)
my_label.configure(text_color=("#333333", "#DCE4EE"),font=("Arial", 24, "bold"))
my_label.pack(padx=5, pady=5)


# --- ENCRYPTION HELPER FUNCTIONS ---

# 1. Function to convert input password text (e.g., "apple123") into a real crypto key
def get_key_from_password(password_text):
    # WARNING: In real applications, this 'salt' should be random and stored.
    # In your scenario, we use a fixed salt so that the same password always yields the same result.
    FIXED_SALT = b'Fixed_Salt_Value_Must_Remain_Secret_123'
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=FIXED_SALT,
        iterations=480000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(password_text.encode()))
    return key

# 2. Function that encrypts the message
def encrypt_message(message, password):
    key = get_key_from_password(password)
    f = Fernet(key)
    encrypted_bytes = f.encrypt(message.encode())
    return encrypted_bytes.decode() # Return as string

# 3. Function that decrypts the message
def decrypt_message(encrypted_message_str, password):
    key = get_key_from_password(password)
    f = Fernet(key)
    try:
        decrypted_bytes = f.decrypt(encrypted_message_str.encode())
        return decrypted_bytes.decode() # Return as string
    except InvalidToken:
        # Throws this error if the password is wrong
        return None


#-------  Save and Encrypt Button -------
def save_encrypt():
    title = my_entry_title.get()
    secret = my_secret_entry.get("1.0", "end-1c")  # Method to get data from Textbox
    master_key = my_entry_key.get()

    if not title or not secret or not master_key:
        messagebox.showerror("Error", "Please fill in all fields!")
        return

    try:
        # Encryption process
        encrypted_secret = encrypt_message(secret, master_key)

        # Save to file process (Appending using 'a' mode)
        # Will create a file named 'my_secret_notes.txt' in the project directory.
        with open("my_secret_notes.txt", "a", encoding="utf-8") as file:
            file.write(f"Title: {title}\n")
            file.write(f"Cipher: {encrypted_secret}\n")
            file.write("-" * 30 + "\n")  # Separator

        messagebox.showinfo("Success", "Your note has been encrypted and saved!")

        # Clear fields
        my_entry_title.delete(0, 'end')
        my_secret_entry.delete("1.0", "end")
        my_entry_key.delete(0, 'end')
        my_entry_title.focus()

    except Exception as e:
        messagebox.showerror("Error", f"An issue occurred: {e}")


# Decrypt Function
def decrypt():
    # Getting the encrypted text to be decrypted from the textbox, stripping whitespaces
    encrypted_text = my_secret_entry.get("1.0", "end-1c").strip()
    master_key = my_entry_key.get()

    if not encrypted_text or not master_key:
        messagebox.showerror("Error", "Please paste the encrypted text into the box and enter the key!")
        return

    # Decryption process
    decrypted_text = decrypt_message(encrypted_text, master_key)

    if decrypted_text:
        # If successful, clear the textbox and write the decrypted text
        my_secret_entry.delete("1.0", "end")
        my_secret_entry.insert("1.0", decrypted_text)
        messagebox.showinfo("Success", "The message successfully decrypted!")
    else:
        # If unsuccessful (Wrong key)
        messagebox.showerror("Error", "Decryption failed! Key might be wrong.")

title_label = customtkinter.CTkLabel(app, text="Enter your title", font=("Arial", 16, "bold"))
title_label.pack(pady=10)
my_entry_title = customtkinter.CTkEntry(app, placeholder_text="your title")
my_entry_title.pack(padx=5, pady=3)

secret_label = customtkinter.CTkLabel(app, text="Enter your secret", font=("Arial", 16))
secret_label.pack(padx=5, pady=3)
my_secret_entry = customtkinter.CTkTextbox(app, width=400, height=250)
my_secret_entry.pack(padx=5, pady=5)

key_label = customtkinter.CTkLabel(app, text="Enter your master key", font=("Arial", 16, "bold"))
key_label.pack(pady=10)
my_entry_key = customtkinter.CTkEntry(app, placeholder_text="your master key", width=300, show="*")
my_entry_key.pack(padx=5, pady=3)

my_save_encrypt_button = customtkinter.CTkButton(master=app,text="Save & Encrypt", command=save_encrypt)
my_save_encrypt_button.pack(padx=5, pady=10)

my_decrypt_button = customtkinter.CTkButton(master=app,text="Decrypt", command=decrypt)
my_decrypt_button.pack(padx=5, pady=5)

app.mainloop()