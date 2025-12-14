"""User-editable configuration for the QR Code Customizer bot.

Fill in the placeholders below before running the bot.
"""

# Folder where generated QR images will be stored.
output_folder = "./output"

# Telegram bot token from @BotFather, for example "123456789:ABC-DEF...".
# REQUIRED: replace this placeholder with your own bot token.
bot_api = "YOUR_TELEGRAM_BOT_TOKEN_HERE"

# Telegram chat ID of the channel/chat that should receive logs.
# Example: "-1001234567890" for a private channel.
log_channel_id = "YOUR_LOG_CHANNEL_ID_HERE"

# Whether to send logs to the log_channel_id above.
# Set to False if you do not want to send logs anywhere.
send_logs = False

# Bot display name and username (used only in messages/captions).
bot_name = "QR Code Customizer"
bot_username = "@your_bot_username_here"

# Messages shown to users.
start_cmd_msg = '''Hi, send me a text and I'll generate its QR code for you 😉'''
help_cmd_msg = '''\
You can send me a text and I'll generate its QR code for you 🙂

You can also customize the colors, add a center logo or turn an image into the QR pattern.'''

error_message = '''Oops :(

Sorry, I couldn't make it but you can try again with another text.'''