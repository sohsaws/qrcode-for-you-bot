# QR Code Customizer Bot

A Telegram bot that generates QR codes from any text or URL and lets users customize the look:

- Change foreground/background colors using HEX values.
- Add a circular center logo.
- Turn an uploaded image into the QR pattern itself (image-colored QR).
- Reset all customizations back to a classic black-on-white QR.

The bot is built with [pyTelegramBotAPI](https://github.com/eternnoir/pyTelegramBotAPI), [qrcode](https://github.com/lincolnloop/python-qrcode) and [Pillow](https://python-pillow.org/).

## Features

- **Simple text → QR**: send any text/URL and receive a QR code image.
- **Inline customization**:
  - Reply keyboard buttons: `❓ Help`, `🔳 Generate QR-Code`.
  - Inline button under each QR: `🎛️ Customization`.
- **Color customization**:
  - Choose whether to edit QR color or background color.
  - Enter a HEX color like `#FF0000` with validation.
- **Center logo**:
  - Upload a PNG/JPG and it will be resized and masked into a circle.
  - Placed in the center of the QR.
  - Mutually exclusive with background image mode.
- **Image-based QR pattern**:
  - Upload an image as *background*.
  - The picture is only visible along the QR modules, similar to branded QRs.
- **Reset**:
  - Inline `♻️ Reset` button under the QR resets colors/logo/background to defaults.

## Requirements

- Python 3.8+ (tested with CPython).
- A Telegram bot token from [@BotFather](https://t.me/BotFather).

## Installation

```bash
git clone https://github.com/your-username/qrcode-for-you-bot.git
cd qrcode-for-you-bot

# (Optional, but recommended) create a virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows use: .venv\\Scripts\\activate

# Install dependencies
pip install -r requirements.txt
```

The `.venv` folder is ignored via `.gitignore`, so it will not be committed to the repository.

## Configuration

Edit `variables.py` and replace the placeholder values:

- `bot_api`: your bot token from BotFather.
- `log_channel_id`: chat ID of a channel/chat that will receive logs (if `send_logs` is `True`).
- `send_logs`: set to `True` if you want logs to be sent to `log_channel_id`, otherwise keep it `False`.
- `output_folder`: folder where generated QR images will be stored (default: `./output`).
- `bot_name` and `bot_username`: for display purposes in messages/captions.

## Running the bot

After configuration, start the bot with:

```bash
python main_qr_code_for_you.py
```

Then open Telegram, find your bot by its username and start a conversation.

## Usage in Telegram

1. Send any text or link.
2. The bot replies with a QR code and two inline buttons: `🎛️ Customization` and `♻️ Reset`.
3. Tap `🎛️ Customization` to open the customization menu:
   - `🎨 Change Colors`
   - `🖼️ Add Center Logo`
   - `🌈 Add Background`
4. During any step you can use the `⬅️ Back` button to return to the customization menu.

### Color customization

- Choose `🎨 Change Colors`.
- Select `🎯 QR color` or `⬜ Background color`.
- Send a HEX color like `#000000` or `#FF0000`.

### Center logo

- Choose `🖼️ Add Center Logo`.
- Upload a PNG/JPG image (square/transparent PNG works best).
- The image will be resized and placed as a circular logo in the center of the QR.

### Image-based background (image = QR pattern)

- Choose `🌈 Add Background`.
- Upload an image.
- The bot will:
  - Resize the image to the QR size.
  - Use the QR modules as a mask so that the picture is visible only where the QR dots are.

### Reset customization

- Tap the inline `♻️ Reset` button under the QR.
- Colors, logo and background are reset to defaults and a classic QR is generated again.

## Credits

This project is originally based on [QR-Code For You Bot](https://github.com/arashnm80/qrcode-for-you-bot) by [arashnm80](https://github.com/arashnm80).

Licensed under the MIT License. See [LICENSE](LICENSE) for details.
