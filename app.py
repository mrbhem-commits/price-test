import streamlit as st
import yfinance as yf
import pandas as pd

st.set_page_config(page_title="Pris-Gjennomsiktighet", layout="wide")

st.title("🔍 Pris-Dekonstruktøren")
st.write("Se hva du *egentlig* betaler for råvarene vs. hva kjedene tar betalt.")

# 1. Hent Live Data (Olje og Valuta)
@st.cache_data(ttl=3600) # Oppdateres hver time
def get_data():
    oil = yf.Ticker("BZ=F").history(period="1d")['Close'].iloc[-1] # Brent Oil
    usd_nok = yf.Ticker("NOK=X").history(period="1d")['Close'].iloc[-1]
    return oil, usd_nok

oil_price_usd, usd_nok = get_data()
oil_price_nok_liter = (oil_price_usd * usd_nok) / 159 # 159 liter i et fat

# 2. Brukerinput i margen
st.sidebar.header("Innstillinger")
pumpepris = st.sidebar.number_input("Pris på stasjonen (per liter)", value=28.0)
produkt = st.sidebar.selectbox("Velg produkt", ["Bensin", "Diesel"])

# 3. Logikk for avgifter (Norske satser 2026)
avgifter = 7.57 if produkt == "Bensin" else 6.70
mva = pumpepris * 0.20
innkjop = oil_price_nok_liter + 2.0 # Legger på 2kr for raffinering/frakt
margin = pumpepris - avgifter - mva - innkjop

# 4. Visning av tall
col1, col2, col3 = st.columns(3)
col1.metric("Råvarepris (NOK/L)", f"{innkjop:.2f} kr")
col2.metric("Statens kake (Avgift+MVA)", f"{(avgifter+mva):.2f} kr")
col3.metric("Selskapets margin", f"{margin:.2f} kr", delta_color="inverse")

# 5. Grafen
chart_data = pd.DataFrame({
    'Kategori': ['Innkjøp', 'Avgifter', 'MVA', 'Margin'],
    'Kroner': [innkjop, avgifter, mva, margin]
})

st.bar_chart(chart_data.set_index('Kategori'))

st.info(f"Data hentet live: Brent Oil ${oil_price_usd:.2f} | USD/NOK: {usd_nok:.2f}")