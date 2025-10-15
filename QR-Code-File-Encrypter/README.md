🔐 Secure File Encryption & Steganography App

A Python + Gradio web app for secure file handling that combines AES-256 encryption, QR-code-based file access, and image steganography.
Built for security enthusiasts, students, and developers who want to explore cryptography & data hiding techniques with an interactive UI.

⚠️ Note: This project is designed to run on Google Colab (not local Python).

✨ Features
🔒 File Encryption & Decryption

AES-based file encryption using pyAesCrypt

Auto-generated QR Code containing file paths for secure sharing

Built-in password strength meter & random secure password generator

Supports .txt, .pdf, and .png files

Maximum file size: 1 GB

🎨 Themes

Choose from 10 custom themes:
Dark, Light, Cyberpunk, Ocean Blue, Forest Green, Sunset Orange, Midnight Purple, Rose Pink, Gold & Black, Neon Green

Dynamic CSS rendering for a modern UI experience

🖼️ Steganography (Hide & Reveal Messages)

Hide secret text inside images using LSB steganography

Extract hidden messages from stego-images

Uses stegano + Pillow (PIL)

🛠️ Tech Stack

Frontend/UI: Gradio

Encryption: pyAesCrypt

QR Code Handling: qrcode
, OpenCV

Steganography: stegano

Image Processing: Pillow
, NumPy
