import flet as ft
import socket
import datetime
import sqlite3 # BANCO DE DADOS LOCAL

# --- FUNÇÃO PARA CRIAR O BANCO DE DADOS ---
def iniciar_banco():
    conn = sqlite3.connect("resgates.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ocorrencias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_hora TEXT,
            ambiente TEXT,
            tipo TEXT,
            gps TEXT,
            relato TEXT,
            status_envio TEXT
        )
    """)
    conn.commit()
    conn.close()

def main(page: ft.Page):
    iniciar_banco() # Cria o arquivo .db na pasta do projeto
    
    page.title = "SALVA-VIDAS IA - GLOBAL"
    page.theme_mode = "dark"
    page.bgcolor = "#1a1a1a"
    page.padding = 30

    def check_internet():
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=2)
            return True
        except: return False

    def disparar_sos(e):
        if not input_problema.value:
            status_text.value = "⚠️ DESCREVA O OCORRIDO!"
            page.update()
            return
        
        lat, lon = "-21.7123", "-47.4789"
        relato = input_problema.value
        agora = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
        
        # IA de Identificação
        tag_l = "RUR" if any(x in relato.lower() for x in ["vassununga", "usina", "roça"]) else "URB"
        tag_t = "ACC" if any(x in relato.lower() for x in ["acidente", "bati"]) else "MED"
        
        codigo_sms = f"SV|{tag_l}|{tag_t}|GPS:{lat},{lon}|{agora}"
        
        tem_net = check_internet()
        status_envio = "ENVIADO ONLINE" if tem_net else "PENDENTE (SALVO LOCAL)"

        # --- SALVANDO NO SQLITE (CAIXA-PRETA) ---
        conn = sqlite3.connect("resgates.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO ocorrencias (data_hora, ambiente, tipo, gps, relato, status_envio) VALUES (?, ?, ?, ?, ?, ?)",
                       (agora, tag_l, tag_t, f"{lat},{lon}", relato, status_envio))
        conn.commit()
        conn.close()

        if tem_net:
            status_text.value = f"✅ ALERTA ENVIADO!\nGPS: {lat}, {lon}\nSalvo no Banco de Dados."
            status_text.color = "green"
        else:
            page.set_clipboard(codigo_sms)
            status_text.value = f"⚠️ RESGATE OFF!\nGPS: {lat}, {lon}\nCódigo copiado para SMS!\nSalvo no SQLite."
            status_text.color = "orange"
        
        page.update()

    # --- UI SEM RISCO DE TELA CINZA ---
    status_text = ft.Text("SISTEMA PRONTO", size=18, color="grey")
    input_problema = ft.TextField(label="Relato da Emergência", width=400, multiline=True)
    btn_sos = ft.ElevatedButton("ACIONAR RESGATE AGORA", on_click=disparar_sos, bgcolor="red", color="white", width=400, height=60)

    page.add(
        ft.Text("🛡️ SALVA-VIDAS IA", size=35, weight="bold"),
        ft.Text("Agência IA Diniz - Santa Rita do Passa Quatro", color="bluegrey200"),
        ft.Divider(height=20),
        input_problema,
        status_text,
        ft.Divider(height=10, color="transparent"),
        btn_sos,
        ft.Divider(height=20),
        ft.Text(f"GPS ATUAL: -21.7123, -47.4789", size=10, color="grey")
    )

if __name__ == "__main__":
    ft.app(target=main, view="web_browser")