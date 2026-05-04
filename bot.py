import os
import sys
import time
import asyncio
from telethon import TelegramClient
from telethon.sessions import StringSession

# --- आपकी डिटेल्स ---
api_id = 31596221
api_hash = 'e763d3598c33d77df1df0713e344c0f1'
target_chat = 'me'  # आपके Saved Messages में जाएगा
source_channel = -1002107725616  

# ⚠️ यहाँ अपना String Session डालें जो आपने पहले निकाला था
session_string = "BVtsOMcBuzfjn6J5UVB0b2BdLGN1133XTqHMCDz0XErnDctBOhOQQHTqGJ_CfUnaWCmdK8S6e7eT5IztspdxqKD-UFp2lu8FIQmHXg-QcHYnMBoDXpuXZr3UpdgXZ4zBX3813r5KFDR_V4hn40xN9EV-yq8Bxzy-HvfC3zfFt6UQXWewB1eA1ta-t7qnC_bQzFyNQhL_pbXJZzFAfIxAaPG3qLhWBNr2W8T9Fs6hwYNb4SzfRrDMZ8iT7mMQr13jhXNhMrorQgBkVzze22brTww2rjffgsv4Y2fuwhuuE3hQl3_bf1GOzOz3aYG95xDvGjvZ9NyhuNbTdi2fndqZiGJsKJ3_vqI="  
# ---------------------

client = TelegramClient(StringSession(session_string), api_id, api_hash, connection_retries=100)

def progress_callback(current, total, action="Processing"):
    if total:
        percent = (current / total) * 100
        speed = current / (time.time() - progress_callback.start_time + 0.0001) / 1024 / 1024  # MB/s
        sys.stdout.write(
            f"\r[{action}] {percent:.2f}% | "
            f"{current / 1024 / 1024:.2f}MB / {total / 1024 / 1024:.2f}MB | "
            f"स्पीड: {speed:.2f} MB/s"
        )
        sys.stdout.flush()

async def main():
    print("चैनलों को लोड किया जा रहा है...")
    await client.get_dialogs()
    
    print(f"चैनल से सभी मीडिया फाइल्स खोजी जा रही हैं...")
    total_messages = 0
    async for message in client.iter_messages(source_channel):
        if message.video or message.photo or message.document:
            total_messages += 1
            
    print(f"कुल {total_messages} फाइल्स मिलीं।")
    
    count = 0
    async for message in client.iter_messages(source_channel, reverse=True):
        if message.video or message.photo or message.document:
            count += 1
            
            try:
                # 1. 0 MB लोकल डेटा डाउनलोड (GitHub के क्लाउड पर)
                progress_callback.start_time = time.time()
                path = await client.download_media(
                    message,
                    progress_callback=lambda c, t: progress_callback(c, t, action="Downloading")
                )
                print("\n✅ डाउनलोड पूरा हुआ।")

                # 2. सुपर-फास्ट अपलोड (Parallel Chunks)
                progress_callback.start_time = time.time()
                uploaded_file = await client.upload_file(
                    path,
                    part_size_kb=512,  # मैक्सिमम पैकेट साइज
                    progress_callback=lambda c, t: progress_callback(c, t, action="Uploading")
                )
                
                await client.send_file(
                    target_chat, 
                    uploaded_file, 
                    caption=message.text or "",
                    force_document=False,
                    supports_streaming=True
                )
                print(f"\n🚀 Saved Messages में सफलतापूर्वक भेज दी गई! ({count}/{total_messages})")
                
                if os.path.exists(path):
                    os.remove(path)
                
                await asyncio.sleep(1)
                
            except Exception as e:
                print(f"\n❌ एरर आई: {e}")
                if 'path' in locals() and os.path.exists(path):
                    os.remove(path)
                await asyncio.sleep(5)

    print(f"\n🎉 शानदार! काम पूरा हो गया।")

with client:
    client.loop.run_until_complete(main())
