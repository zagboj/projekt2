import streamlit as st
from magazyn import (
    DZIALY_MAGAZYNU,
    generuj_towary,
    niskie_stany,
    podsumowanie_dzialow,
    przyjecie,
    wydanie,
)

st.set_page_config(page_title="Magazyn – Etap 1", layout="wide")
st.title("Magazyn (Etap 1 – pamięć RAM)")

# Generowanie danych tylko raz na sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

df_aktualny = st.session_state["towary"]
istniejace_nazwy = sorted(df_aktualny["nazwa"].tolist())

# Szybkie podsumowanie KPI
col_kpi1, col_kpi2, col_kpi3 = st.columns(3)
col_kpi1.metric("Liczba pozycji", len(df_aktualny))
col_kpi2.metric("Łączna liczba sztuk", int(df_aktualny["liczba"].sum()))
col_kpi3.metric("Działy magazynu", df_aktualny["dzial"].nunique())

st.divider()

# Formularz operacji magazynowych
with st.form("formularz_magazyn", clear_on_submit=False):
    st.subheader("Przyjęcie / Wydanie towaru")
    c1, c2 = st.columns(2)
    with c1:
        wybor_towaru = st.selectbox(
            "Towar (istniejący)",
            options=[""] + istniejace_nazwy,
            index=0,
        )
        nowy_towar = st.text_input(
            "Lub wpisz nazwę nowego towaru (przy przyjęciu)",
            placeholder="np. Kabel HDMI 2m",
        )
    with c2:
        dzial_nowego = st.selectbox(
            "Dział (dla nowego towaru)",
            options=DZIALY_MAGAZYNU,
        )
        ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)

    operacja = st.radio("Operacja", options=["Przyjęcie", "Wydanie"], horizontal=True)
    zatwierdz = st.form_submit_button("Zatwierdź", type="primary")

if zatwierdz:
    nazwa_docelowa = nowy_towar.strip() if nowy_towar.strip() else wybor_towaru
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                df_aktualny, nazwa_docelowa, int(ilosc), dzial=dzial_nowego
            )
            st.success(f"Przyjęto {int(ilosc)} szt. towaru: {nazwa_docelowa}")
        else:
            st.session_state["towary"] = wydanie(df_aktualny, nazwa_docelowa, int(ilosc))
            st.success(f"Wydano {int(ilosc)} szt. towaru: {nazwa_docelowa}")
        st.rerun()
    except ValueError as exc:
        st.error(str(exc))

# Filtrowanie po dziale
st.subheader("Stan magazynu i wykresy zapasów")
wszystkie_dzialy = ["Wszystkie"] + sorted(df_aktualny["dzial"].unique().tolist())
wybrany_filtr = st.selectbox("Filtruj widok po dziale", options=wszystkie_dzialy)

if wybrany_filtr == "Wszystkie":
    df_widok = df_aktualny
else:
    df_widok = df_aktualny.loc[df_aktualny["dzial"] == wybrany_filtr].copy()

# Dwa wykresy obok siebie
col_w1, col_w2 = st.columns(2)
with col_w1:
    st.caption(f"Stan zapasów według towarów ({wybrany_filtr})")
    st.bar_chart(df_widok.set_index("nazwa")["liczba"])

with col_w2:
    st.caption("Łączny stan zapasów według działów magazynu")
    df_dzialy = podsumowanie_dzialow(df_aktualny)
    st.bar_chart(df_dzialy.set_index("dzial")["liczba"])

# Tabela główna i tabela niskich stanów
st.dataframe(
    df_widok.rename(columns={"nazwa": "Towar", "dzial": "Dział", "liczba": "Liczba"}),
    use_container_width=True,
    hide_index=True,
)

prog = st.slider("Próg niskich stanów", min_value=0, max_value=20, value=5)
df_niskie = niskie_stany(df_widok, prog=prog)
st.caption(f"Towary na wyczerpaniu (stan ≤ {prog}): {len(df_niskie)} szt. pozycji")
st.dataframe(
    df_niskie.rename(columns={"nazwa": "Towar", "dzial": "Dział", "liczba": "Liczba"}),
    use_container_width=True,
    hide_index=True,
)
