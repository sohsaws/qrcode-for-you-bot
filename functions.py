from needed_modules import *

def generate_qr(user_id, text, fg_color="#000000", bg_color="#ffffff"):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder, exist_ok=True)
    output_file_path = f"{output_folder}/{user_id}.png"

    # Check if the file already exists and remove it
    if os.path.exists(output_file_path):
        os.remove(output_file_path)

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(text)
    qr.make(fit=True)
    img = qr.make_image(fill_color=fg_color, back_color=bg_color)
    img.save(output_file_path)