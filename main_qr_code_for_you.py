from needed_modules import *
from functions import *
from log import *

# Initialize Telegram bot with token from variables.py
bot = telebot.TeleBot(bot_api)

# In-memory per-user state:
# {
#   chat_id: {
#       "last_text": str,
#       "fg_color": "#RRGGBB",
#       "bg_color": "#RRGGBB",
#       "center_logo": bytes | None,
#       "background": bytes | None,
#       "mode": str | None,  # current step in customization flow
#   }
# }
user_state = {}

# Label used for the navigation button in reply keyboards
BACK_BUTTON_TEXT = "⬅️ Back"


# === Helper functions ===

def send_customization_menu(chat_id):
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    colors_button = telebot.types.KeyboardButton("🎨 Change Colors")
    center_logo_button = telebot.types.KeyboardButton("🖼️ Add Center Logo")
    background_button = telebot.types.KeyboardButton("🌈 Add Background")
    markup.add(colors_button)
    markup.add(center_logo_button)
    markup.add(background_button)
    bot.send_message(chat_id, \
                        "Choose what you want to customize:", \
                        reply_markup=markup)


def generate_and_send_qr(chat_id, text):
    """Generate a QR for the given text, apply customizations and send it."""
    state = user_state.get(chat_id, {})
    fg = state.get("fg_color", "#000000")
    bg = state.get("bg_color", "#ffffff")
    center_logo_bytes = state.get("center_logo")
    background_bytes = state.get("background")

    # generate base QR with colors
    generate_qr(chat_id, text, fg_color=fg, bg_color=bg)
    output_file_path = f"{output_folder}/{chat_id}.png"

    try:
        if background_bytes:
            # Make the uploaded image itself form the QR pattern.
            qr_img = Image.open(output_file_path).convert("L")
            bg_img = Image.open(BytesIO(background_bytes)).convert("RGBA")

            bg_img = bg_img.resize(qr_img.size, Image.LANCZOS)

            # Derive mask from QR: True modules get value 255, empty cells 0.
            mask = qr_img.point(lambda x: 255 if x < 200 else 0, "L")
            # Inverted mask for non-module cells.
            inv_mask = ImageOps.invert(mask)

            final_img = bg_img.copy()

            # Whiten non-module areas so the picture is only clearly visible where QR modules exist.
            white_layer = Image.new("RGBA", final_img.size, (255, 255, 255, 255))
            final_img.paste(white_layer, (0, 0), mask=inv_mask)

            final_img.save(output_file_path)

        elif center_logo_bytes:
            # Apply circular center logo
            qr_img = Image.open(output_file_path).convert("RGBA")
            logo_img = Image.open(BytesIO(center_logo_bytes)).convert("RGBA")

            qr_w, qr_h = qr_img.size
            # logo size ~30% of QR's smallest dimension
            logo_size = int(min(qr_w, qr_h) * 0.3)
            logo_img.thumbnail((logo_size, logo_size), Image.LANCZOS)

            # Make logo circular
            mask = Image.new("L", logo_img.size, 0)
            draw = ImageDraw.Draw(mask)
            draw.ellipse((0, 0, logo_img.size[0], logo_img.size[1]), fill=255)
            logo_img.putalpha(mask)

            pos = (
                (qr_w - logo_img.width) // 2,
                (qr_h - logo_img.height) // 2,
            )
            qr_img.paste(logo_img, pos, mask=logo_img)
            qr_img.save(output_file_path)
    except Exception as e:
        log(f"{bot_name} log:\n\nError applying customization for user {chat_id}: {e}")

    # Always send the final QR image with inline controls.
    with open(output_file_path, 'rb') as photo:
        markup = telebot.types.InlineKeyboardMarkup()
        customize_button = telebot.types.InlineKeyboardButton("🎛️ Customization", callback_data="customize_qr")
        reset_button = telebot.types.InlineKeyboardButton("♻️ Reset", callback_data="reset_qr")
        markup.add(customize_button, reset_button)
        bot.send_photo(chat_id, \
                        photo, \
                        # reply_to_message_id=message.message_id, \
                        caption = f"{bot_username}\n\n{text}", \
                        reply_markup=markup)

 # === Command handlers (/start, /help) ===


@bot.message_handler(commands=['start'])
def start_sent(message):
    log(f"{bot_name} log:\n\nstart command received from user {message.chat.id}")
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    help_button = telebot.types.KeyboardButton("❓ Help")
    generate_button = telebot.types.KeyboardButton("🔳 Generate QR-Code")
    markup.add(help_button, generate_button)
    bot.send_message(message.chat.id, \
                        start_cmd_msg, \
                        disable_web_page_preview=True, \
                        reply_markup=markup)

@bot.message_handler(commands=['help'])
def help_sent(message):
    log(f"{bot_name} log:\n\nhelp command received from user {message.chat.id}")
    bot.send_message(message.chat.id, \
                        help_cmd_msg, \
                        disable_web_page_preview=True)

@bot.message_handler(func=lambda message: message.text == "❓ Help")
def help_button_handler(message):
    help_sent(message)

@bot.message_handler(func=lambda message: message.text == "🔳 Generate QR-Code")
def generate_button_handler(message):
    log(f"{bot_name} log:\n\nGenerate QR-Code button pressed by user {message.chat.id}")
    bot.send_message(message.chat.id, \
                        "Please send the text, and I’ll generate a QR code for you 😊")

 # === Basic QR generation from plain text ===


@bot.message_handler(func=lambda message: (
    bool(message.text)
    and user_state.get(message.chat.id, {}).get("mode") is None
    and message.text not in [
        "❓ Help",
        "🔳 Generate QR-Code",
        "🎨 Change Colors",
        "🖼️ Add Center Logo",
        "🌈 Add Background",
        "🎯 QR color",
        "⬜ Background color",
        BACK_BUTTON_TEXT,
    ]
))
def send_qr(message):
    state = user_state.get(message.chat.id, {})
    state["last_text"] = message.text
    if "fg_color" not in state:
        state["fg_color"] = "#000000"
    if "bg_color" not in state:
        state["bg_color"] = "#ffffff"
    state["mode"] = None
    user_state[message.chat.id] = state

    log(f"{bot_name} log:\n\nText from user {message.chat.id}:\n\n{message.text}")
    generate_and_send_qr(message.chat.id, message.text)

 # === Inline button callbacks (Customization / Reset) ===


@bot.callback_query_handler(func=lambda call: call.data == "customize_qr")
def customization_callback(call):
    chat_id = call.message.chat.id
    log(f"{bot_name} log:\n\nCustomization button pressed by user {call.from_user.id}")
    bot.answer_callback_query(call.id)

    state = user_state.get(chat_id)
    if not state or "last_text" not in state:
        bot.send_message(chat_id, \
                            "I don't know what to customize. Please send me text again to generate a QR-code.")
        return

    send_customization_menu(chat_id)


@bot.callback_query_handler(func=lambda call: call.data == "reset_qr")
def reset_customization_callback(call):
    chat_id = call.message.chat.id
    state = user_state.get(chat_id, {})
    last_text = state.get("last_text")
    if not last_text:
        bot.answer_callback_query(call.id, "Nothing to reset yet.")
        return
    state["fg_color"] = "#000000"
    state["bg_color"] = "#ffffff"
    state["center_logo"] = None
    state["background"] = None
    state["mode"] = None
    user_state[chat_id] = state
    bot.answer_callback_query(call.id, "Customization reset.")
    generate_and_send_qr(chat_id, last_text)


 # === Color customization flow ===


@bot.message_handler(func=lambda message: message.text == "🎨 Change Colors")
def change_colors_handler(message):
    chat_id = message.chat.id
    state = user_state.get(chat_id)
    if not state or "last_text" not in state:
        bot.send_message(chat_id, \
                            "Please send me the text first so I can generate a QR-code.")
        return
    state["mode"] = "choose_color_part"
    user_state[chat_id] = state
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    fg_button = telebot.types.KeyboardButton("🎯 QR color")
    bg_button = telebot.types.KeyboardButton("⬜ Background color")
    back_button = telebot.types.KeyboardButton(BACK_BUTTON_TEXT)
    markup.add(fg_button, bg_button)
    markup.add(back_button)
    bot.send_message(chat_id, \
                        "Which color do you want to change?", \
                        reply_markup=markup)


@bot.message_handler(func=lambda message: message.text == "🎯 QR color")
def choose_fg_color(message):
    chat_id = message.chat.id
    state = user_state.get(chat_id)
    if not state or "last_text" not in state:
        bot.send_message(chat_id, \
                            "Please send me the text first so I can generate a QR-code.")
        return
    state["mode"] = "choose_fg"
    user_state[chat_id] = state
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    back_button = telebot.types.KeyboardButton(BACK_BUTTON_TEXT)
    markup.add(back_button)
    bot.send_message(chat_id, \
                        "Send me the QR color as HEX, for example #000000 (black) or #FF0000 (red).", \
                        reply_markup=markup)


@bot.message_handler(func=lambda message: message.text == "⬜ Background color")
def choose_bg_color(message):
    chat_id = message.chat.id
    state = user_state.get(chat_id)
    if not state or "last_text" not in state:
        bot.send_message(chat_id, \
                            "Please send me the text first so I can generate a QR-code.")
        return
    state["mode"] = "choose_bg"
    user_state[chat_id] = state
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    back_button = telebot.types.KeyboardButton(BACK_BUTTON_TEXT)
    markup.add(back_button)
    bot.send_message(chat_id, \
                        "Send me the background color as HEX, for example #FFFFFF (white) or #000000 (black).", \
                        reply_markup=markup)


def is_valid_hex_color(value):
    if not isinstance(value, str):
        return False
    value = value.strip()
    if not value.startswith("#") or len(value) != 7:
        return False
    try:
        int(value[1:], 16)
        return True
    except ValueError:
        return False


@bot.message_handler(func=lambda message: user_state.get(message.chat.id, {}).get("mode") in ["choose_fg", "choose_bg"])
def color_value_handler(message):
    chat_id = message.chat.id
    state = user_state.get(chat_id, {})
    mode = state.get("mode")
    color = message.text.strip()

    if color == BACK_BUTTON_TEXT:
        state["mode"] = None
        user_state[chat_id] = state
        if "last_text" not in state:
            bot.send_message(chat_id, \
                                "Please send me the text first so I can generate a QR-code.")
            return
        send_customization_menu(chat_id)
        return

    if not is_valid_hex_color(color):
        bot.send_message(chat_id, \
                            "Please send a valid HEX color like #FF0000.")
        return

    if mode == "choose_fg":
        state["fg_color"] = color
    elif mode == "choose_bg":
        state["bg_color"] = color
    state["mode"] = None
    user_state[chat_id] = state

    text = state.get("last_text")
    if not text:
        bot.send_message(chat_id, \
                            "I don't have any text to regenerate. Please send me the text again.")
        return

    generate_and_send_qr(chat_id, text)


 # === Back navigation from customization steps ===


@bot.message_handler(func=lambda message: message.text == BACK_BUTTON_TEXT)
def back_handler(message):
    chat_id = message.chat.id
    state = user_state.get(chat_id, {})
    state["mode"] = None
    user_state[chat_id] = state
    if "last_text" not in state:
        bot.send_message(chat_id, \
                            "Please send me the text first so I can generate a QR-code.")
        return
    send_customization_menu(chat_id)


 # === Center logo & background image flows ===


@bot.message_handler(func=lambda message: message.text == "🖼️ Add Center Logo")
def center_logo_start(message):
    chat_id = message.chat.id
    state = user_state.get(chat_id)
    if not state or "last_text" not in state:
        bot.send_message(chat_id, \
                            "Please send me the text first so I can generate a QR-code.")
        return
    # prepare to receive logo image; center logo and background are mutually exclusive
    state["mode"] = "await_center_logo"
    state["background"] = None
    user_state[chat_id] = state
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    back_button = telebot.types.KeyboardButton(BACK_BUTTON_TEXT)
    markup.add(back_button)
    bot.send_message(chat_id, \
                        "Please send the logo image as a PNG (photo or file). "
                        "For best results, use a square image with transparent background.", \
                        reply_markup=markup)


@bot.message_handler(func=lambda message: message.text == "🌈 Add Background")
def background_start(message):
    chat_id = message.chat.id
    state = user_state.get(chat_id)
    if not state or "last_text" not in state:
        bot.send_message(chat_id, \
                            "Please send me the text first so I can generate a QR-code.")
        return
    # prepare to receive background image; background and center logo are mutually exclusive
    state["mode"] = "await_background"
    state["center_logo"] = None
    user_state[chat_id] = state
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    back_button = telebot.types.KeyboardButton(BACK_BUTTON_TEXT)
    markup.add(back_button)
    bot.send_message(chat_id, \
                        "Please send the background image as a PNG (photo or file). "
                        "It will be used behind the QR-code, so avoid very noisy images.", \
                        reply_markup=markup)


 # === Image upload handler (used for logo/background) ===


@bot.message_handler(content_types=["photo", "document"])
def image_handler(message):
    chat_id = message.chat.id
    state = user_state.get(chat_id)
    if not state:
        return

    mode = state.get("mode")
    if mode not in ["await_center_logo", "await_background"]:
        return

    file_id = None
    if message.content_type == "photo" and message.photo:
        file_id = message.photo[-1].file_id
    elif message.content_type == "document":
        if not message.document.mime_type or not message.document.mime_type.startswith("image/"):
            bot.send_message(chat_id, "Please send an image file (PNG or JPG).")
            return
        file_id = message.document.file_id

    if not file_id:
        bot.send_message(chat_id, "I couldn't read the image. Please try again.")
        return

    file_info = bot.get_file(file_id)
    downloaded = bot.download_file(file_info.file_path)

    if mode == "await_center_logo":
        state["center_logo"] = downloaded
    elif mode == "await_background":
        state["background"] = downloaded
    state["mode"] = None
    user_state[chat_id] = state

    text = state.get("last_text")
    if not text:
        bot.send_message(chat_id, \
                            "I don't have any text to regenerate. Please send me the text again.")
        return

    generate_and_send_qr(chat_id, text)


bot.infinity_polling()
