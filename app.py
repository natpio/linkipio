import streamlit as st
import pandas as pd
from streamlit_gsheets import GSheetsConnection

# Konfiguracja strony
st.set_page_config(page_title="Vortex Link Hub", page_icon="🔗", layout="wide")
st.title("🔗 Vortex Link Hub - Baza Linków")

# Nawiązanie połączenia z Google Sheets
# Wymaga ustawienia .streamlit/secrets.toml
conn = st.connection("gsheets", type=GSheetsConnection)

# Pobranie danych z arkusza (zakładając, że arkusz nazywa się 'Linki')
# Parametr ttl (time to live) określa, co ile sekund odświeżać cache
df = conn.read(worksheet="Sheet1", ttl=60)

# Czyszczenie pustych wierszy, jeśli ktoś zostawi w arkuszu
df = df.dropna(subset=['URL'])

# --- PANEL BOCZNY (FILTROWANIE) ---
st.sidebar.header("Opcje filtrowania")
kategorie = df['Kategoria'].dropna().unique().tolist()
wybrana_kategoria = st.sidebar.selectbox("Wybierz kategorię:", ["Wszystkie"] + kategorie)

wyszukiwarka = st.sidebar.text_input("Szukaj po nazwie:")

# --- LOGIKA FILTROWANIA ---
dane_filtrowane = df.copy()

if wybrana_kategoria != "Wszystkie":
    dane_filtrowane = dane_filtrowane[dane_filtrowane['Kategoria'] == wybrana_kategoria]

if wyszukiwarka:
    # Wyszukiwanie case-insensitive
    dane_filtrowane = dane_filtrowane[dane_filtrowane['Nazwa'].str.contains(wyszukiwarka, case=False, na=False)]

# --- WYŚWIETLANIE WYNIKÓW ---
st.markdown("---")

if dane_filtrowane.empty:
    st.info("Brak linków spełniających kryteria wyszukiwania.")
else:
    # Używamy kolumn, żeby kafelki z linkami ładnie się układały (np. po 3 w rzędzie)
    kolumny = st.columns(3)
    
    for index, row in dane_filtrowane.iterrows():
        col = kolumny[index % 3]
        with col:
            with st.container(border=True):
                st.subheader(row['Nazwa'])
                st.caption(f"Kategoria: {row['Kategoria']}")
                # Przycisk otwierający link w nowej karcie
                st.link_button(f"Przejdź do strony ↗", row['URL'], use_container_width=True)
