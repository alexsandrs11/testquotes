import asyncio
import websockets
import json
import hmac
import hashlib
import base64
import time
import uuid

# ==== ТВОИ ДАННЫЕ ====
WEB_API_ID = "7d5a3148-b8cd-4979-beca-7f305a057e5d"
WEB_API_KEY = "YGABkSMYAFk4Ystn"     # это "api_key"
WEB_API_SECRET = "CPqfnyyERjcSd4FnsrRY7r2XYdqa3erysYqCaXyEjA3ye3MtEw7E9p5kYCsjfyNK"  # добавь сюда свой secret
DEVICE_ID = "my-device-id"
APP_SESSION_ID = "my-session-id"

WS_URL = "wss://marginalttlivewebapi.fxopen.net/feed"

# ==== ПОДПИСЬ ====
def make_signature(ts_ms):
    msg = f"{ts_ms}{WEB_API_ID}{WEB_API_KEY}".encode("utf-8")
    dig = hmac.new(WEB_API_SECRET.encode("utf-8"), msg, hashlib.sha256).digest()
    return base64.b64encode(dig).decode("utf-8")

# ==== ЛОГИН ====
def build_login():
    ts_ms = str(int(time.time() * 1000))
    signature = make_signature(ts_ms)
    return {
        "Id": str(uuid.uuid4()),
        "Request": "Login",
        "Params": {
            "AuthType": "HMAC",
            "WebApiId": WEB_API_ID,
            "WebApiKey": WEB_API_KEY,
            "Timestamp": ts_ms,
            "Signature": signature,
            "DeviceId": DEVICE_ID,
            "AppSessionId": APP_SESSION_ID
        }
    }

# ==== ПОДПИСКА ====
def build_subscribe(symbol="EURUSD", depth=1, freq=1):
    return {
        "Id": str(uuid.uuid4()),
        "Request": "FeedSubscribe",
        "Params": {
            "Subscribe": [{
                "Symbol": symbol,
                "BookDepth": depth,
                "FrequencyPriority": freq
            }]
        }
    }

# ==== ОСНОВНОЙ ЦИКЛ ====
async def run():
    async with websockets.connect(WS_URL) as ws:
        print("Соединение установлено")

        login_msg = build_login()
        print("Отправили авторизацию:", login_msg)
        await ws.send(json.dumps(login_msg))

        login_resp = await ws.recv()
        print("Ответ на авторизацию:", login_resp)

        # если ошибка — завершаем
        if '"Error"' in login_resp:
            print("Авторизация не удалась")
            return

        sub_msg = build_subscribe()
        print("Отправили подписку:", sub_msg)
        await ws.send(json.dumps(sub_msg))

        while True:
            msg = await ws.recv()
            print("Сообщение:", msg)

if __name__ == "__main__":
    asyncio.run(run())




