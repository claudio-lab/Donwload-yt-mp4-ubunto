#!/usr/bin/env python3
"""YT MP4 Downloader - aplicação simples para baixar vídeos do YouTube em MP4."""

import os
import queue
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

try:
    import yt_dlp
except ImportError:
    yt_dlp = None

QUALIDADES = {
    "Melhor disponível": "bv*[ext=mp4]+ba[ext=m4a]/bv*+ba/b[ext=mp4]/b",
    "1080p": "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/bv*[height<=1080]+ba/b[height<=1080]",
    "720p": "bv*[height<=720][ext=mp4]+ba[ext=m4a]/bv*[height<=720]+ba/b[height<=720]",
    "480p": "bv*[height<=480][ext=mp4]+ba[ext=m4a]/bv*[height<=480]+ba/b[height<=480]",
    "360p": "bv*[height<=360][ext=mp4]+ba[ext=m4a]/bv*[height<=360]+ba/b[height<=360]",
}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("YT MP4 Downloader")
        self.geometry("720x560")
        self.minsize(600, 480)

        self.fila = queue.Queue()
        self.a_baixar = False
        self.pasta = tk.StringVar(value=os.path.expanduser("~/Vídeos")
                                  if os.path.isdir(os.path.expanduser("~/Vídeos"))
                                  else os.path.expanduser("~/Videos"))
        self.qualidade = tk.StringVar(value="Melhor disponível")

        self._montar_interface()
        self.after(100, self._processar_fila)

        if yt_dlp is None:
            messagebox.showerror("Falta o yt-dlp",
                                 "O módulo yt-dlp não está instalado.\nCorra o install.sh primeiro.")

    # ---------- Interface ----------
    def _montar_interface(self):
        pad = {"padx": 10, "pady": 5}

        ttk.Label(self, text="URLs do YouTube (uma por linha):").pack(anchor="w", **pad)
        frame_txt = ttk.Frame(self)
        frame_txt.pack(fill="both", expand=True, padx=10)
        self.txt_urls = tk.Text(frame_txt, height=8, wrap="none")
        self.txt_urls.pack(side="left", fill="both", expand=True)
        sb = ttk.Scrollbar(frame_txt, command=self.txt_urls.yview)
        sb.pack(side="right", fill="y")
        self.txt_urls.config(yscrollcommand=sb.set)

        botoes_url = ttk.Frame(self)
        botoes_url.pack(fill="x", **pad)
        ttk.Button(botoes_url, text="Colar", command=self._colar).pack(side="left")
        ttk.Button(botoes_url, text="Limpar", command=lambda: self.txt_urls.delete("1.0", "end")).pack(side="left", padx=5)

        opcoes = ttk.Frame(self)
        opcoes.pack(fill="x", **pad)
        ttk.Label(opcoes, text="Pasta:").pack(side="left")
        ttk.Entry(opcoes, textvariable=self.pasta).pack(side="left", fill="x", expand=True, padx=5)
        ttk.Button(opcoes, text="Escolher…", command=self._escolher_pasta).pack(side="left")

        opcoes2 = ttk.Frame(self)
        opcoes2.pack(fill="x", **pad)
        ttk.Label(opcoes2, text="Qualidade:").pack(side="left")
        ttk.Combobox(opcoes2, textvariable=self.qualidade, values=list(QUALIDADES),
                     state="readonly", width=20).pack(side="left", padx=5)
        self.btn_baixar = ttk.Button(opcoes2, text="⬇  Baixar MP4", command=self._iniciar)
        self.btn_baixar.pack(side="right")

        self.lbl_estado = ttk.Label(self, text="Pronto.")
        self.lbl_estado.pack(anchor="w", **pad)
        self.progresso = ttk.Progressbar(self, maximum=100)
        self.progresso.pack(fill="x", padx=10)

        ttk.Label(self, text="Registo:").pack(anchor="w", **pad)
        self.txt_log = tk.Text(self, height=8, state="disabled", bg="#1e1e1e", fg="#d4d4d4")
        self.txt_log.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def _colar(self):
        try:
            texto = self.clipboard_get()
        except tk.TclError:
            return
        atual = self.txt_urls.get("1.0", "end").strip()
        self.txt_urls.insert("end", ("\n" if atual else "") + texto.strip())

    def _escolher_pasta(self):
        p = filedialog.askdirectory(initialdir=self.pasta.get())
        if p:
            self.pasta.set(p)

    def _log(self, msg):
        self.txt_log.config(state="normal")
        self.txt_log.insert("end", msg + "\n")
        self.txt_log.see("end")
        self.txt_log.config(state="disabled")

    # ---------- Download ----------
    def _iniciar(self):
        if self.a_baixar or yt_dlp is None:
            return
        urls = [u.strip() for u in self.txt_urls.get("1.0", "end").splitlines() if u.strip()]
        if not urls:
            messagebox.showwarning("Sem URLs", "Cole pelo menos uma URL do YouTube.")
            return
        pasta = self.pasta.get()
        os.makedirs(pasta, exist_ok=True)
        self.a_baixar = True
        self.btn_baixar.config(state="disabled")
        threading.Thread(target=self._baixar, args=(urls, pasta, QUALIDADES[self.qualidade.get()]),
                         daemon=True).start()

    def _baixar(self, urls, pasta, formato):
        def hook(d):
            if d["status"] == "downloading":
                total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                feito = d.get("downloaded_bytes", 0)
                pct = feito * 100 / total if total else 0
                self.fila.put(("progresso", pct, d.get("_speed_str", "").strip()))
            elif d["status"] == "finished":
                self.fila.put(("estado", "A juntar vídeo e áudio…"))

        opts = {
            "format": formato,
            "merge_output_format": "mp4",
            "outtmpl": os.path.join(pasta, "%(title)s.%(ext)s"),
            "progress_hooks": [hook],
            "noplaylist": True,
            "quiet": True,
            "no_warnings": True,
            "postprocessors": [{"key": "FFmpegVideoRemuxer", "preferedformat": "mp4"}],
        }

        ok = falhas = 0
        for i, url in enumerate(urls, 1):
            self.fila.put(("estado", f"[{i}/{len(urls)}] A obter informação…"))
            try:
                with yt_dlp.YoutubeDL(opts) as ydl:
                    info = ydl.extract_info(url, download=False)
                    titulo = info.get("title", url)
                    self.fila.put(("log", f"▶ {titulo}"))
                    self.fila.put(("estado", f"[{i}/{len(urls)}] A baixar: {titulo}"))
                    ydl.download([url])
                self.fila.put(("log", "   ✔ Concluído"))
                ok += 1
            except Exception as e:  # noqa: BLE001
                self.fila.put(("log", f"   ✖ Erro em {url}: {e}"))
                falhas += 1
        self.fila.put(("fim", ok, falhas, pasta))

    def _processar_fila(self):
        try:
            while True:
                item = self.fila.get_nowait()
                tipo = item[0]
                if tipo == "progresso":
                    self.progresso["value"] = item[1]
                    if item[2]:
                        texto = self.lbl_estado.cget("text").split("  —")[0]
                        self.lbl_estado.config(text=f"{texto}  — {item[1]:.0f}% ({item[2]})")
                elif tipo == "estado":
                    self.lbl_estado.config(text=item[1])
                elif tipo == "log":
                    self._log(item[1])
                elif tipo == "fim":
                    _, ok, falhas, pasta = item
                    self.a_baixar = False
                    self.btn_baixar.config(state="normal")
                    self.progresso["value"] = 100 if ok else 0
                    self.lbl_estado.config(text=f"Terminado: {ok} ok, {falhas} com erro.")
                    self._log(f"— Ficheiros guardados em: {pasta}")
                    if ok:
                        messagebox.showinfo("Concluído", f"{ok} vídeo(s) baixado(s) em:\n{pasta}")
        except queue.Empty:
            pass
        self.after(100, self._processar_fila)


if __name__ == "__main__":
    App().mainloop()
