import os
import base64
import io
import tkinter as tk
from tkinter.scrolledtext import ScrolledText

import mss
from PIL import Image
from openai import OpenAI

client = OpenAI()  # reads OPENAI_API_KEY from env

def screenshot_png_bytes() -> bytes:
    with mss.mss() as sct:
        monitor = sct.monitors[1]  # primary monitor; change if needed
        shot = sct.grab(monitor)
        img = Image.frombytes("RGB", shot.size, shot.rgb)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()

def png_bytes_to_data_url(png_bytes: bytes) -> str:
    b64 = base64.b64encode(png_bytes).decode("utf-8")
    return f"data:image/png;base64,{b64}"

class MiniAssistant(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Mini Assistant")
        self.attributes("-topmost", True)
        self.geometry("420x520")

        self.chat = ScrolledText(self, wrap="word")
        self.chat.pack(fill="both", expand=True, padx=8, pady=8)
        self.chat.insert("end", "Assistant ready.\n")

        row = tk.Frame(self)
        row.pack(fill="x", padx=8, pady=(0, 8))

        self.entry = tk.Entry(row)
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", lambda e: self.send_text())

        tk.Button(row, text="Send", command=self.send_text).pack(side="left", padx=(8, 0))
        tk.Button(self, text="📸 Analyze screen", command=self.analyze_screen).pack(fill="x", padx=8, pady=(0, 8))

    def add(self, who, text):
        self.chat.insert("end", f"{who}: {text}\n")
        self.chat.see("end")

    def send_text(self):
        msg = self.entry.get().strip()
        if not msg:
            return
        self.entry.delete(0, "end")
        self.add("You", msg)

        resp = client.responses.create(
            model="gpt-4.1-mini",
            input=msg
        )
        self.add("Assistant", resp.output_text)

    def analyze_screen(self):
        self.add("You", "[analyze my screen]")
        png = screenshot_png_bytes()
        data_url = png_bytes_to_data_url(png)

        prompt = (
            "You are my on-device assistant. Describe what you see on the screen, "
            "and list the most likely next actions I might want."
        )

        resp = client.responses.create(
            model="gpt-4.1-mini",
            input=[{
                "role": "user",
                "content": [
                    {"type": "input_text", "text": prompt},
                    {"type": "input_image", "image_url": data_url},
                ],
            }],
        )
        self.add("Assistant", resp.output_text)

if __name__ == "__main__":
    MiniAssistant().mainloop()