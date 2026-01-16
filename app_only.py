import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Magazzino Remoto", layout="centered")

# --- COLLEGAMENTO A GOOGLE SHEETS ---
# Sostituisci l'URL qui sotto con quello del tuo foglio creato nello STEP 1
URL_FOGLIO = "INCOLLA_QUI_IL_TUO_URL_DI_GOOGLE_SHEETS"

conn = st.connection("gsheets", type=GSheetsConnection)

def carica_dati():
    return conn.read(spreadsheet=URL_FOGLIO, usecols=[0,1,2,3,4])

st.title("📦 Magazzino Tecnico Live")

menu = st.sidebar.radio("Menu", ["Magazziniere (Carico)", "Tecnico (Ritiro/Scarico)", "Giacenza Totale"])

if menu == "Magazziniere (Carico)":
    st.subheader("Carico Nuova Merce")
    with st.form("nuovo_modem"):
        sn = st.text_input("Seriale (S/N)")
        mod = st.selectbox("Modello", ["FritzBox", "ZTE", "Huawei", "Altro"])
        if st.form_submit_button("Aggiungi a Google Sheets"):
            df_attuale = carica_dati()
            nuovo = pd.DataFrame([{"Seriale": sn, "Modello": mod, "Stato": "In Magazzino", "Tecnico": "-", "Data": datetime.now().strftime("%d/%m/%y %H:%M")}])
            df_aggiornato = pd.concat([df_attuale, nuovo], ignore_index=True)
            conn.update(spreadsheet=URL_FOGLIO, data=df_aggiornato)
            st.success("Caricato!")

elif menu == "Tecnico (Ritiro/Scarico)":
    st.subheader("Operazione Rapida")
    
    # AGGIUNTA FOTOCAMERA per scansione (funziona da mobile)
    foto_codice = st.camera_input("Inquadra il codice a barre del modem")
    
    sn_manuale = st.text_input("Oppure scrivi il Seriale a mano")
    nome = st.text_input("Tuo Nome")
    azione = st.radio("Azione", ["Prendo in carico", "Ho installato (Scarico)"])
    
    if st.button("Conferma"):
        df_attuale = carica_dati()
        sn_da_usare = sn_manuale # Per ora usiamo il manuale, la foto serve come prova
        
        if sn_da_usare in df_attuale['Seriale'].values:
            idx = df_attuale.index[df_attuale['Seriale'] == sn_da_usare].tolist()[0]
            df_attuale.at[idx, 'Stato'] = "Preso" if azione == "Prendo in carico" else "Installato"
            df_attuale.at[idx, 'Tecnico'] = nome
            df_attuale.at[idx, 'Data'] = datetime.now().strftime("%d/%m/%y %H:%M")
            conn.update(spreadsheet=URL_FOGLIO, data=df_attuale)
            st.success("Aggiornato in tempo reale!")
        else:
            st.error("Seriale non trovato nel foglio Google!")

else:
    st.subheader("Situazione in tempo reale")
    df_attuale = carica_dati()
    st.dataframe(df_attuale)