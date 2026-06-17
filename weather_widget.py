"""
Widget de Clima e Hora para o Desktop (Windows)
================================================
Mostra um pequeno cartão flutuante no canto da tela com:
  - Relógio e data (hora local do seu PC, sem precisar de internet)
  - Clima atual do seu local (via Google Weather API)

Como usar:
  1. Instale a dependência:  pip install requests
  2. Cole sua API Key do Google na constante GOOGLE_API_KEY abaixo.
  3. Rode:  python weather_widget.py
     (ou "pythonw weather_widget.py" para não abrir janela de console)

Arraste o widget com o botão esquerdo do mouse.
Clique no "×" no canto superior direito (ou tecla Esc) para fechar.
"""

import os
import tkinter as tk
import threading
import queue
import time
from datetime import datetime

import requests
from dotenv import load_dotenv

# ============================================================
#  CONFIGURAÇÃO
# ============================================================

load_dotenv()
GOOGLE_API_KEY = os.environ.get("GOOGLE_WEATHER_API_KEY", "")

WEATHER_REFRESH_SECONDS = 15 * 60          # busca o clima de novo a cada 15 min
UNITS = "METRIC"                           # "METRIC" (°C) ou "IMPERIAL" (°F)

# ============================================================
#  APARÊNCIA
# ============================================================
WIDTH, HEIGHT, RADIUS = 300, 205, 22
CHROMA_KEY = "#FF00FE"     # cor "mágica" que vira transparente (truque do Windows)
CARD_COLOR = "#1B2030"     # cor de fundo do cartão
TEXT_MAIN = "#FFFFFF"
TEXT_SUB = "#9AA5B5"
ACCENT = "#5EE6D0"

result_queue = queue.Queue()


# ============================================================
#  FUNÇÕES AUXILIARES DE DESENHO
# ============================================================
def round_rectangle(canvas, x1, y1, x2, y2, radius, **kwargs):
    """Desenha um retângulo com cantos arredondados em um Canvas do tkinter."""
    points = [
        x1 + radius, y1, x2 - radius, y1, x2, y1, x2, y1 + radius,
        x2, y2 - radius, x2, y2, x2 - radius, y2, x1 + radius, y2,
        x1, y2, x1, y2 - radius, x1, y1 + radius, x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


# ============================================================
#  DADOS: LOCALIZAÇÃO E CLIMA
# ============================================================
def detect_location():
    """Detecta automaticamente latitude/longitude/cidade pelo IP (gratuito, sem chave)."""
    try:
        resp = requests.get("http://ip-api.com/json/", timeout=6)
        data = resp.json()
        if data.get("status") == "success":
            return {
                "lat": data["lat"],
                "lon": data["lon"],
                "city": data.get("city", "Local desconhecido"),
                "region": data.get("regionName", ""),
            }
    except Exception as exc:
        print(f"[localização] erro: {exc}")
    return None


def fetch_weather(lat, lon):
    """Consulta a Google Weather API (currentConditions) para a posição informada."""
    url = "https://weather.googleapis.com/v1/currentConditions:lookup"
    params = {
        "key": GOOGLE_API_KEY,
        "location.latitude": lat,
        "location.longitude": lon,
        "unitsSystem": UNITS,
    }
    try:
        resp = requests.get(url, params=params, timeout=8)
        resp.raise_for_status()
        data = resp.json()
        return {
            "temp": round(data["temperature"]["degrees"]),
            "feels_like": round(data["feelsLikeTemperature"]["degrees"]),
            "humidity": data.get("relativeHumidity"),
            "condition_text": data["weatherCondition"]["description"]["text"],
            "condition_type": data["weatherCondition"].get("type", ""),
            "is_daytime": data.get("isDaytime", True),
            "unit_symbol": "°C" if data["temperature"]["unit"] == "CELSIUS" else "°F",
        }
    except Exception as exc:
        print(f"[clima] erro: {exc}")
        return None


def condition_emoji(condition_type, is_daytime):
    t = (condition_type or "").upper()
    if "THUNDER" in t:
        return "⛈️"
    if "SNOW" in t or "HAIL" in t:
        return "❄️"
    if "RAIN" in t or "SHOWER" in t:
        return "🌧️"
    if "WIND" in t and "RAIN" not in t:
        return "💨"
    if "CLOUD" in t:
        return "⛅" if "PARTLY" in t or "MOSTLY_CLEAR" in t else "☁️"
    if "CLEAR" in t:
        return "☀️" if is_daytime else "🌙"
    return "🌡️"


def weather_worker():
    """Roda em segundo plano: detecta local 1x e busca o clima periodicamente."""
    location = detect_location()
    if location is None:
        result_queue.put({"error": "Não foi possível detectar sua localização."})
        return
    result_queue.put({"location": location})

    while True:
        if not GOOGLE_API_KEY:
            result_queue.put({"error": "Crie o arquivo .env com sua GOOGLE_WEATHER_API_KEY (veja README)."})
        else:
            weather = fetch_weather(location["lat"], location["lon"])
            if weather:
                result_queue.put({"weather": weather})
            else:
                result_queue.put({"error": "Clima indisponível (cheque a API key / internet)."})
        time.sleep(WEATHER_REFRESH_SECONDS)


# ============================================================
#  INTERFACE (WIDGET)
# ============================================================
class WeatherWidget(tk.Tk):
    DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
            "sexta-feira", "sábado", "domingo"]
    MESES = ["jan", "fev", "mar", "abr", "mai", "jun",
              "jul", "ago", "set", "out", "nov", "dez"]

    def __init__(self):
        super().__init__()
        self.overrideredirect(True)            # sem borda/título
        self.attributes("-topmost", True)       # sempre por cima
        self.config(bg=CHROMA_KEY)
        self.attributes("-transparentcolor", CHROMA_KEY)  # cantos "vazam" e ficam invisíveis

        # posiciona no canto inferior direito da tela
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        x, y = sw - WIDTH - 30, sh - HEIGHT - 80
        self.geometry(f"{WIDTH}x{HEIGHT}+{x}+{y}")

        self.canvas = tk.Canvas(self, width=WIDTH, height=HEIGHT,
                                 bg=CHROMA_KEY, highlightthickness=0)
        self.canvas.pack()
        round_rectangle(self.canvas, 2, 2, WIDTH - 2, HEIGHT - 2, RADIUS,
                         fill=CARD_COLOR, outline="")

        # botão fechar
        close_btn = self.canvas.create_text(WIDTH - 20, 18, text="×",
                                             fill=TEXT_SUB, font=("Segoe UI", 14, "bold"))
        self.canvas.tag_bind(close_btn, "<Button-1>", lambda e: self.destroy())

        # relógio e data
        self.clock_id = self.canvas.create_text(WIDTH / 2, 42, text="--:--:--",
                                                  fill=TEXT_MAIN, font=("Segoe UI", 28, "bold"))
        self.date_id = self.canvas.create_text(WIDTH / 2, 70, text="",
                                                 fill=TEXT_SUB, font=("Segoe UI", 10))

        self.canvas.create_line(22, 86, WIDTH - 22, 86, fill="#2C334A")

        # clima
        self.emoji_id = self.canvas.create_text(48, 122, text="🌡️", font=("Segoe UI Emoji", 28))
        self.temp_id = self.canvas.create_text(WIDTH / 2 + 35, 116, text="--°",
                                                fill=ACCENT, font=("Segoe UI", 26, "bold"))
        self.condition_id = self.canvas.create_text(WIDTH / 2, 150, text="Carregando...",
                                                      fill=TEXT_SUB, font=("Segoe UI", 9))
        self.detail_id = self.canvas.create_text(WIDTH / 2, 168, text="",
                                                   fill=TEXT_SUB, font=("Segoe UI", 9))
        self.city_id = self.canvas.create_text(WIDTH / 2, 188, text="Detectando local...",
                                                 fill=TEXT_SUB, font=("Segoe UI", 9, "bold"))

        # arrastar com o mouse
        self.canvas.bind("<ButtonPress-1>", self._start_move)
        self.canvas.bind("<B1-Motion>", self._do_move)
        self.bind("<Escape>", lambda e: self.destroy())

        threading.Thread(target=weather_worker, daemon=True).start()
        self._update_clock()
        self._poll_queue()

    # -------- arrastar janela --------
    def _start_move(self, event):
        self._drag_x, self._drag_y = event.x, event.y

    def _do_move(self, event):
        x = self.winfo_x() + (event.x - self._drag_x)
        y = self.winfo_y() + (event.y - self._drag_y)
        self.geometry(f"+{x}+{y}")

    # -------- relógio (hora local do PC, atualiza a cada segundo) --------
    def _update_clock(self):
        now = datetime.now()
        data_str = f"{self.DIAS[now.weekday()]}, {now.day} de {self.MESES[now.month - 1]}"
        self.canvas.itemconfig(self.clock_id, text=now.strftime("%H:%M:%S"))
        self.canvas.itemconfig(self.date_id, text=data_str)
        self.after(1000, self._update_clock)

    # -------- aplica dados que chegam da thread de rede --------
    def _poll_queue(self):
        try:
            while True:
                item = result_queue.get_nowait()
                if "location" in item:
                    loc = item["location"]
                    city_text = loc["city"]
                    if loc.get("region"):
                        city_text += f" - {loc['region']}"
                    self.canvas.itemconfig(self.city_id, text=city_text)
                elif "weather" in item:
                    w = item["weather"]
                    self.canvas.itemconfig(self.temp_id, text=f"{w['temp']}{w['unit_symbol']}")
                    self.canvas.itemconfig(self.emoji_id,
                                            text=condition_emoji(w["condition_type"], w["is_daytime"]))
                    self.canvas.itemconfig(self.condition_id, text=w["condition_text"])
                    detail = f"sensação {w['feels_like']}{w['unit_symbol']}"
                    if w.get("humidity") is not None:
                        detail += f"  ·  umidade {w['humidity']}%"
                    self.canvas.itemconfig(self.detail_id, text=detail)
                elif "error" in item:
                    self.canvas.itemconfig(self.condition_id, text=item["error"])
        except queue.Empty:
            pass
        self.after(500, self._poll_queue)


if __name__ == "__main__":
    if not GOOGLE_API_KEY:
        print("⚠️  Crie um arquivo .env com GOOGLE_WEATHER_API_KEY=sua_chave (veja README.md).")
    app = WeatherWidget()
    app.mainloop()