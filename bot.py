import asyncio
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
import os
import random
import threading
from telethon import TelegramClient
from telethon.sessions import StringSession

API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
STRING_SESSION = os.environ["STRING_SESSION"]

CHAT_ID = -1005913349132
TEXT = "тку"
MIN_MINUTES = 41
MAX_MINUTES = 44  # Случайная задержка 41–44 мин, чтобы не спалиться античитом


class PingHandler(BaseHTTPRequestHandler):

  def do_GET(self):
    self.send_response(200)
    self.send_header("Content-type", "text/plain")
    self.end_headers()
    self.wfile.write(b"OK")

  def do_HEAD(self):
    self.send_response(200)
    self.end_headers()

  def log_message(self, format, *args):
    pass


def start_web_server():
  port = int(os.environ.get("PORT", 10000))
  server = HTTPServer(("0.0.0.0", port), PingHandler)
  print(f"Веб-сервер запущен на порту {port}", flush=True)
  server.serve_forever()


async def main():
  client = TelegramClient(StringSession(STRING_SESSION), API_ID, API_HASH)
  await client.connect()

  if not await client.is_user_authorized():
    print(
        "ОШИБКА: Сессия недействительна! Сгенерируй новую STRING_SESSION.",
        flush=True,
    )
    return

  print("Юзербот успешно вошёл в аккаунт!", flush=True)

  # Загружаем список чатов, чтобы Telethon нашёл нужную группу
  await client.get_dialogs()
  entity = await client.get_entity(CHAT_ID)

  while True:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
      await client.send_message(entity, TEXT)
      print(f"[{now}] Отправлено: {TEXT}", flush=True)
    except Exception as e:
      print(f"[{now}] Ошибка отправки: {e}", flush=True)

    wait_sec = random.randint(MIN_MINUTES * 60, MAX_MINUTES * 60)
    print(
        f"Следующая отправка через {wait_sec // 60} мин."
        f" {wait_sec % 60} сек.",
        flush=True,
    )
    await asyncio.sleep(wait_sec)


if __name__ == "__main__":
  threading.Thread(target=start_web_server, daemon=True).start()
  asyncio.run(main())