import flet as ft
import socket
import datetime
import sqlite3
import requests

# --- CONFIGURAÇÕES SUPABASE ---
SUPABASE_URL = "https://kdmuwifgfufcyvmymidi.supabase.co/rest/v1/ocorrencias_resgate"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImtkbXV3aWZnZnVmY3l2bXltaWRpIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzQ2NzM0NzAsImV4cCI6MjA5MDI0OTQ3MH0.hggYjoNqh8DnUUZreGfYhP6J1zpJiqrStKAY-1MZNJE"

def iniciar_banco_local():
    conn = sqlite3.connect("resgates.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ocorrencias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_hora TEXT,
            ambiente TEXT,
            tipo TEXT,
            gps TEXT,
            relato TEXT
        )
    """)
    conn.commit()
    conn.close()

def main(page: ft.Page):
    iniciar_banco_local()
    
    page.title = "🛡️ SALVA-VIDAS IA - AGÊNCIA DINIZ"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#1a1a1a"
    page.padding = 30
    page.window_width = 450
    page.window_height = 800
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    def check_internet():
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=2)
            return True
        except: return False

    def disparar_sos(e):
        if not input_problema.value:
            status_text.value = "⚠️ DESCREVA O OCORRIDO!"
            status_text.color = ft.Colors.RED_400
            page.update()
            return
        
        status_text.value = "⏳ PROCESSANDO IA..."
        status_text.color = ft.Colors.BLUE_400
        page.update()

        # Coordenadas fixas de Santa Rita do Passa Quatro
        lat, lon = "-21.7123", "-47.4789"
        gps_atual = f"{lat}, {lon}"
        relato = input_problema.value
        agora = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
        
        # IA de Classificação
        tag_l = "RURAL (Vassununga/Usina)" if any(x in relato.lower() for x in ["vassununga", "usina", "roça", "sitio"]) else "URBANO"
        tag_t = "ACIDENTE/TRAUMA" if any(x in relato.lower() for x in ["acidente", "bati", "cai", "batida"]) else "EMERGÊNCIA MÉDICA"
        
        # Atualiza a UI com os dados técnicos
        txt_gps.value = f"📍 LOCALIZAÇÃO: {gps_atual}"
        txt_ia.value = f"🤖 IA: {tag_l} | {tag_t}"
        
        # 1. SALVAR LOCAL
        try:
            conn = sqlite3.connect("resgates.db")
            cursor = conn.cursor()
            cursor.execute("INSERT INTO ocorrencias (data_hora, ambiente, tipo, gps, relato) VALUES (?, ?, ?, ?, ?)",
                           (agora, tag_l, tag_t, gps_atual, relato))
            conn.commit()
            conn.close()
        except: pass

        # 2. ENVIAR SUPABASE
        enviado_nuvem = False
        if check_internet():
            try:
                headers = {
                    "apikey": SUPABASE_KEY,
                    "Authorization": f"Bearer {SUPABASE_KEY}",
                    "Content-Type": "application/json",
                    "Prefer": "return=minimal"
                }
                payload = {
                    "relato": relato,
                    "ambiente": tag_l[:3].upper(), # Envia apenas o código (RUR/URB)
                    "tipo_emergencia": tag_t[:3].upper(),
                    "coordenadas_gps": gps_atual,
                    "status_processamento": "ENVIADO_IA"
                }
                res = requests.post(SUPABASE_URL, headers=headers, json=payload, timeout=5)
                if res.status_code in [200, 201]:
                    enviado_nuvem = True
            except: pass

        if enviado_nuvem:
            status_text.value = "✅ RESGATE GLOBAL ATIVADO!"
            status_text.color = ft.Colors.GREEN_400
        else:
            codigo_sms = f"SV|{tag_l[:3]}|{tag_t[:3]}|GPS:{gps_atual}|{agora}"
            page.set_clipboard(codigo_sms)
            status_text.value = "⚠️ OFFLINE! SMS COPIADO."
            status_text.color = ft.Colors.ORANGE_400
        
        page.update()

    # --- ELEMENTOS DA UI LUXO ---
    status_text = ft.Text("SISTEMA DE PRONTIDÃO ATIVO", size=14, color=ft.Colors.GREY_500)
    txt_gps = ft.Text("", size=12, color=ft.Colors.BLUE_200, weight=ft.FontWeight.BOLD)
    txt_ia = ft.Text("", size=12, color=ft.Colors.GREEN_200)
    
    input_problema = ft.TextField(
        label="Relato da Emergência",
        hint_text="Ex: Acidente na entrada da Vassununga",
        width=400,
        multiline=True,
        min_lines=3,
        border_radius=10,
        border_color=ft.Colors.BLUE_900
    )
    
    btn_sos = ft.ElevatedButton(
        content=ft.Text("ACIONAR RESGATE AGORA", size=20, weight=ft.FontWeight.BOLD),
        on_click=disparar_sos,
        bgcolor=ft.Colors.RED_700,
        color=ft.Colors.WHITE,
        width=400,
        height=70,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12))
    )

    page.add(
        ft.Container(
            content=ft.Column(
                controls=[
                    ft.Icon(ft.Icons.SHIELD_ROUNDED, size=60, color=ft.Colors.BLUE_400),
                    ft.Text("🛡️ SALVA-VIDAS IA", size=36, weight=ft.FontWeight.BOLD),
                    ft.Text("Agência IA Diniz - Santa Rita", size=12, color=ft.Colors.BLUE_100),
                    ft.Divider(height=20, color="transparent"),
                    input_problema,
                    status_text,
                    txt_gps, # Mostra a localização após o clique
                    txt_ia,  # Mostra a análise da IA após o clique
                    ft.Divider(height=10, color="transparent"),
                    btn_sos,
                    ft.Divider(height=30, color="transparent"),
                    ft.Text("Sincronização Ativa: SQLite + Supabase Cloud", size=10, color=ft.Colors.GREY_700),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER
            ),
            padding=20
        )
    )

if __name__ == "__main__":
    ft.app(target=main)