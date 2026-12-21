import streamlit as st
from magazyn import generuj_towary, niskie_stany, przyjecie, wydanie

st.set_page_config(page_title="Magazyn – Etap 1", layout="centered")
st.title("Magazyn (Etap 1 – pamięć RAM)")

# Generowanie danych tylko raz na sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

df_aktualny = st.session_state["towary"]
istniejace_nazwy = sorted(df_aktualny["nazwa"].tolist())

with st.form("formularz_magazyn", clear_on_submit=False):
    wybor_towaru = st.selectbox(
        "Towar (istniejący)",
        options=[""] + istniejace_nazwy,
        index=0,
    )
    nowy_towar = st.text_input(
        "Towar (lub wpisz nazwę nowego towaru przy przyjęciu)",
        placeholder="np. Kabel HDMI 2m",
    )
    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    operacja = st.radio("Operacja", options=["Przyjęcie", "Wydanie"], horizontal=True)
    zatwierdz = st.form_submit_button("Zatwierdź")

if zatwierdz:
    nazwa_docelowa = nowy_towar.strip() if nowy_towar.strip() else wybor_towaru
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(df_aktualny, nazwa_docelowa, int(ilosc))
            st.success(f"Przyjęto {int(ilosc)} szt. towaru: {nazwa_docelowa}")
        else:
            st.session_state["towary"] = wydanie(df_aktualny, nazwa_docelowa, int(ilosc))
            st.success(f"Wydano {int(ilosc)} szt. towaru: {nazwa_docelowa}")
        st.rerun()
    except ValueError as exc:
        st.error(str(exc))

st.subheader("Stan magazynu")
st.dataframe(st.session_state["towary"], use_container_width=True, hide_index=True)

prog = st.slider("Próg niskich stanów", min_value=0, max_value=20, value=5)
st.caption("Towary na wyczerpaniu (stan ≤ próg):")
st.dataframe(niskie_stany(st.session_state["towary"], prog=prog), use_container_width=True, hide_index=True)
