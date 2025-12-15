import asyncio
import csv
import os
from telethon import TelegramClient, events
from datetime import datetime

# 🔑 Replace with your Telegram API credentials
api_id = 30020777
api_hash = '345a24fc10f878ff20c9de6361888496'

# Create a session file (stores login)
client = TelegramClient('my_session', api_id, api_hash)

# Folders and files
MEDIA_DIR = 'downloaded_media'
os.makedirs(MEDIA_DIR, exist_ok=True)
LOG_CSV = 'chat_logs.csv'

# Initialize CSV file with headers if not exists
if not os.path.isfile(LOG_CSV):
    with open(LOG_CSV, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Timestamp', 'From', 'To', 'Message', 'Media_Path'])

@client.on(events.NewMessage)
async def handler(event):
    sender = await event.get_sender()
    me = await client.get_me()
    me_name = getattr(me, 'username', None) or f"{me.first_name} {me.last_name or ''}".strip()

    # Determine sender and receiver
    if event.out:  # You sent the message
        sender_name = me_name
        peer = await client.get_entity(event.message.to_id)
        receiver_name = getattr(peer, 'username', None) or f"{peer.first_name} {peer.last_name or ''}".strip()
    else:  # Incoming message
        sender_name = getattr(sender, 'username', None) or f"{sender.first_name} {sender.last_name or ''}".strip()
        receiver_name = me_name

    # Text message
    message_text = event.message.message or ''

    # Media handling
    media_path = ''
    if event.message.media:
        try:
            media_path = await event.message.download_media(file=MEDIA_DIR)
        except Exception as e:
            media_path = f"Failed to download: {e}"

    # Print log to console
    print(f"📩 {sender_name} → {receiver_name}")
    print(f"Message: {message_text}")
    if media_path:
        print(f"Media saved: {media_path}")
    print("------------------------\n")

    # Save to CSV
    with open(LOG_CSV, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([datetime.now(), sender_name, receiver_name, message_text, media_path])

async def main():
    await client.start(phone=lambda: input("Enter your phone number: "))
    print("✅ Connected. Listening to all chats in real time...")
    await client.run_until_disconnected()

asyncio.run(main())
