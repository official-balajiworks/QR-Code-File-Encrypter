!pip install pyAesCrypt qrcode opencv-python stegano
import os
import gradio as gr
import pyAesCrypt
import qrcode
import cv2
import numpy as np
import random
import string
from stegano import lsb
from PIL import Image
import re

# Buffer size for encryption/decryption
BUFFER_SIZE = 64 * 1024  # 64KB
FILE_SIZE_LIMIT = 1 * 1024 * 1024 * 1024  # 1GB

THEMES = {
    "Dark Mode": {"bg": "#222", "text": "#FFF", "button": "#0f62fe"},
    "Light Mode": {"bg": "#FFF", "text": "#000", "button": "#0f62fe"},
    "Cyberpunk": {"bg": "#000", "text": "#0ff", "button": "#ff00ff"},
    "Ocean Blue": {"bg": "#003366", "text": "#66ccff", "button": "#ff9900"},
    "Forest Green": {"bg": "#004d00", "text": "#80ff80", "button": "#33cc33"},
    "Sunset Orange": {"bg": "#ff6600", "text": "#fff5e6", "button": "#cc3300"},
    "Midnight Purple": {"bg": "#2e004f", "text": "#e6ccff", "button": "#8000ff"},
    "Rose Pink": {"bg": "#ff99cc", "text": "#660033", "button": "#ff0066"},
    "Gold & Black": {"bg": "#000000", "text": "#ffd700", "button": "#b8860b"},
    "Neon Green": {"bg": "#003300", "text": "#00ff00", "button": "#33ff33"},
}

# Generate CSS based on theme
def generate_css(theme_name):
    theme = THEMES.get(theme_name, THEMES["Dark Mode"])
    return f"""
    <style>
        body {{
            background-color: {theme['bg']};
            color: {theme['text']};
            font-family: Arial, sans-serif;
        }}
        .gradio-container {{
            background: {theme['bg']};
            padding: 20px;
            border-radius: 15px;
        }}
        h1 {{
            color: {theme['text']};
            text-align: center;
        }}
        button {{
            background-color: {theme['button']} !important;
            color: white !important;
            border-radius: 5px;
            padding: 10px 15px;
        }}
    </style>
    """


def password_strength(password):
    strength_meter = 0
    if len(password) >= 6:
        strength_meter += 1
    if re.search(r'[A-Za-z]', password):
        strength_meter += 1
    if re.search(r'[0-9]', password):
        strength_meter += 1
    if re.search(r'[@$!%*#?&]', password):
        strength_meter += 1
    return (strength_meter / 4) * 100

def generate_password():
    chars = string.ascii_letters + string.digits + "@$!%*#?&"
    password = ''.join(random.choice(chars) for _ in range(12))
    return password, password

def encrypt_file(file, password):
    if not file or not password:
        return None, None, "❌ Please provide a file and a password."

    if os.path.getsize(file) > FILE_SIZE_LIMIT:
        return None, None, "❌ File too large! Max 1GB."

    encrypted_file = f"/content/encrypted_{os.path.basename(file.name)}"
    with open(file.name, "rb") as f_in, open(encrypted_file, "wb") as f_out:
        pyAesCrypt.encryptStream(f_in, f_out, password, BUFFER_SIZE)

    qr_path = generate_qr(encrypted_file)
    return encrypted_file, qr_path, "✅ Encryption successful!"

def decrypt_file(qr_code, password):
    if not qr_code or not password:
        return None, "❌ Please upload a QR code and enter a password."

    encrypted_file_path = scan_qr(qr_code.name)
    if not encrypted_file_path:
        return None, "❌ QR Code scanning failed!"

    decrypted_file = f"/content/decrypted_{os.path.basename(encrypted_file_path).replace('encrypted_', '')}"
    with open(encrypted_file_path, "rb") as f_in, open(decrypted_file, "wb") as f_out:
        pyAesCrypt.decryptStream(f_in, f_out, password, BUFFER_SIZE, os.stat(encrypted_file_path).st_size)

    return decrypted_file, "✅ Decryption successful!"

def generate_qr(file_path):
    qr = qrcode.QRCode()
    qr.add_data(file_path)
    qr.make(fit=True)
    img = qr.make_image(fill_color=(0, 0, 0), back_color="white")
    qr_path = "/content/qr_code.png"
    img.save(qr_path)
    return qr_path

def scan_qr(qr_code_path):
    img = cv2.imread(qr_code_path)
    detector = cv2.QRCodeDetector()
    data, _, _ = detector.detectAndDecode(img)
    return data if data else None

def hide_message(image, message):
    try:
        img = Image.fromarray(image.astype('uint8'))
        output_path = "hidden.png"
        secret = lsb.hide(img, message)
        secret.save(output_path)
        return output_path
    except Exception as e:
        return f"Error: {str(e)}"

def reveal_message(image):
    try:
        img = Image.fromarray(image.astype('uint8'))
        message = lsb.reveal(img)
        return message if message else "No hidden message found."
    except Exception as e:
        return f"Error: {str(e)}"

with gr.Blocks() as app:
    gr.Markdown("# Secure File Encryption & Steganography")

    # Theme selector
    theme_selector = gr.Dropdown(list(THEMES.keys()), value="Dark Mode", label="🎨 Select Theme")
    theme_css = gr.HTML(generate_css("Dark Mode"))

    def update_theme(selected_theme):
        return generate_css(selected_theme)

    theme_selector.change(update_theme, inputs=[theme_selector], outputs=[theme_css])



    with gr.Tab("Encrypt"):
        encrypt_file_input = gr.File(label="📂 Upload a file", file_types=[".txt", ".pdf", ".png"], type="filepath")
        encrypt_password_input = gr.Textbox(label="🔑 Password", type="password")
        strength_meter = gr.Slider(label="Password Strength", minimum=0, maximum=100, interactive=False)
        password_generator = gr.Button("🔄 Generate Secure Password")
        generated_password_display = gr.Textbox(label="🔑 Generated Password", interactive=False)
        encrypt_button = gr.Button("🔒 Encrypt")
        encrypt_output = gr.File(label="📥 Download Encrypted File")
        qr_output = gr.Image(label="📲 QR Code", type="filepath")
        encrypt_status = gr.Textbox(label="ℹ️ Status", interactive=False)

        encrypt_password_input.change(password_strength, inputs=[encrypt_password_input], outputs=[strength_meter])
        password_generator.click(generate_password, outputs=[encrypt_password_input, generated_password_display])
        encrypt_button.click(encrypt_file, inputs=[encrypt_file_input, encrypt_password_input], outputs=[encrypt_output, qr_output, encrypt_status])

    with gr.Tab("Decrypt"):
        decrypt_qr_input = gr.File(label="📸 Upload QR Code", type="filepath")
        decrypt_password_input = gr.Textbox(label="🔑 Password", type="password")
        decrypt_button = gr.Button("🔓 Decrypt")
        decrypt_output = gr.File(label="📥 Download Decrypted File")
        decrypt_status = gr.Textbox(label="ℹ️ Status", interactive=False)

        decrypt_button.click(decrypt_file, inputs=[decrypt_qr_input, decrypt_password_input], outputs=[decrypt_output, decrypt_status])

    with gr.Tab("Steganography"):
        with gr.Tab("Hide Message"):
            img_input = gr.Image()
            text_input = gr.Textbox(label="Secret Message")
            btn_hide = gr.Button("Hide Message")
            img_output = gr.Image()
            btn_hide.click(hide_message, inputs=[img_input, text_input], outputs=img_output)

        with gr.Tab("Reveal Message"):
            img_input2 = gr.Image()
            btn_reveal = gr.Button("Reveal Message")
            text_output = gr.Textbox()
            btn_reveal.click(reveal_message, inputs=[img_input2], outputs=text_output)

app.launch()