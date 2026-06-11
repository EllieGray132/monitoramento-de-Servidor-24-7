import paramiko
import time
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import winsound

# ==============================
# CONFIG SFTP
# ==============================

HOST = "sftp.mideacarrier.com"
PORT = 50000
USER = "SFTP_49129391"
PASSWORD = "F39B#h3RLLXsdj@"

PASTA = "/data/LISTA_SEPARACAO/SAIDA"

INTERVALO = 3
TEMPO_ALERTA = 10

# ==============================

arquivos_vistos = {}
arquivos_alertados = set()

rodando = False
sftp = None


def alerta_urgente(mensagem):

    winsound.Beep(2500, 800)
    winsound.Beep(2500, 800)

    janela.deiconify()
    janela.lift()
    janela.attributes("-topmost", True)
    janela.after(3000, lambda: janela.attributes("-topmost", False))

    messagebox.showwarning("ALERTA SFTP", mensagem)


def conectar():

    global sftp

    while True:
        try:

            status_servidor.config(text="CONECTADO", fg="lime")

            transport = paramiko.Transport((HOST, PORT))
            transport.connect(username=USER, password=PASSWORD)

            sftp = paramiko.SFTPClient.from_transport(transport)

            return

        except Exception:

            status_servidor.config(text="DESCONECTADO", fg="red")
            time.sleep(5)


def atualizar_tabela(nome, hora, tempo, status):

    if nome in tabela.get_children():

        tabela.item(
            nome,
            values=(nome, hora, tempo, status)
        )

    else:

        tabela.insert(
            "",
            "end",
            iid=nome,
            values=(nome, hora, tempo, status)
        )


def remover_da_tabela(nome):

    if nome in tabela.get_children():
        tabela.delete(nome)


def monitorar():

    global rodando

    conectar()

    while rodando:

        try:

            agora = datetime.now()

            arquivos = sftp.listdir_attr(PASTA)

            txts = [a for a in arquivos if a.filename.lower().endswith(".txt")]

            total_txt.set(len(txts))

            nomes_servidor = []

            for arquivo in txts:

                nome = arquivo.filename
                nomes_servidor.append(nome)

                mod_time = datetime.fromtimestamp(arquivo.st_mtime)
                hora = mod_time.strftime("%H:%M:%S")

                tempo_parado = (agora - mod_time).total_seconds() / 60

                tempo_str = f"{round(tempo_parado,1)} min"

                if tempo_parado > TEMPO_ALERTA:

                    status = "🔴"

                    if nome not in arquivos_alertados:

                        alerta_urgente(
                            f"Arquivo parado\n\n{nome}\n\n{tempo_str}"
                        )

                        arquivos_alertados.add(nome)

                else:
                    status = "🟢"

                atualizar_tabela(nome, hora, tempo_str, status)

                arquivos_vistos[nome] = mod_time

            # remover arquivos que saíram do servidor

            for nome in list(arquivos_vistos.keys()):

                if nome not in nomes_servidor:

                    remover_da_tabela(nome)

                    arquivos_vistos.pop(nome)

                    if nome in arquivos_alertados:
                        arquivos_alertados.remove(nome)

            time.sleep(INTERVALO)

        except Exception:

            conectar()


def iniciar():

    global rodando

    if not rodando:

        rodando = True

        thread = threading.Thread(target=monitorar, daemon=True)
        thread.start()


def parar():

    global rodando
    rodando = False


# ==============================
# INTERFACE
# ==============================

janela = tk.Tk()
janela.title("Monitor SFTP")
janela.geometry("900x600")
janela.configure(bg="#111111")

titulo = tk.Label(
    janela,
    text="MONITOR SFTP",
    font=("Segoe UI", 22, "bold"),
    bg="#111111",
    fg="white"
)

titulo.pack(pady=10)

frame_status = tk.Frame(janela, bg="#111111")
frame_status.pack()

tk.Label(
    frame_status,
    text="Servidor:",
    bg="#111111",
    fg="white"
).grid(row=0, column=0)

status_servidor = tk.Label(
    frame_status,
    text="DESCONECTADO",
    fg="red",
    bg="#111111"
)

status_servidor.grid(row=0, column=1, padx=10)

total_txt = tk.IntVar()

tk.Label(
    frame_status,
    text="TXT encontrados:",
    bg="#111111",
    fg="white"
).grid(row=1, column=0)

tk.Label(
    frame_status,
    textvariable=total_txt,
    fg="cyan",
    bg="#111111"
).grid(row=1, column=1)

frame_botoes = tk.Frame(janela, bg="#111111")
frame_botoes.pack(pady=10)

tk.Button(
    frame_botoes,
    text="Iniciar",
    width=15,
    bg="#238636",
    fg="white",
    command=iniciar
).grid(row=0, column=0, padx=10)

tk.Button(
    frame_botoes,
    text="Parar",
    width=15,
    bg="#da3633",
    fg="white",
    command=parar
).grid(row=0, column=1, padx=10)

# ==============================
# TABELA
# ==============================

style = ttk.Style()
style.theme_use("default")

style.configure(
    "Treeview",
    background="#0d1117",
    foreground="white",
    fieldbackground="#0d1117",
    rowheight=25
)

colunas = ("Arquivo", "Hora envio", "Tempo parado", "Status")

tabela = ttk.Treeview(
    janela,
    columns=colunas,
    show="headings",
    height=20
)

for col in colunas:

    tabela.heading(col, text=col)
    tabela.column(col, anchor="center")

tabela.pack(fill="both", expand=True, pady=20)

janela.mainloop()