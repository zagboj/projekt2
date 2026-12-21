from __future__ import annotations

import random
import pandas as pd

# Dostępne działy magazynu
DZIALY_MAGAZYNU: list[str] = [
    "Pasywne",
    "Mikrokontrolery i czujniki",
    "Zasilanie i przewody",
    "Automatyka",
]

# Przykładowe towary wraz z przypisanym działem (7 pozycji)
DOMYSLNE_TOWARY: list[tuple[str, str]] = [
    ("Rezystor 10k SMD", "Pasywne"),
    ("Kondensator 100uF", "Pasywne"),
    ("Mikrokontroler ESP32", "Mikrokontrolery i czujniki"),
    ("Czujnik temperatury BME280", "Mikrokontrolery i czujniki"),
    ("Przewód USB-C 1m", "Zasilanie i przewody"),
    ("Zasilacz 24V 5A", "Zasilanie i przewody"),
    ("Przekaźnik SSR", "Automatyka"),
]


def _normalizuj_nazwe(nazwa: str) -> str:
    """Usuwa zbędne spacje z nazwy towaru i sprawdza, czy nie jest pusta."""
    czysta = nazwa.strip()
    if not czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    return czysta


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje powtarzalny DataFrame z początkowymi stanami i działami magazynu."""
    rng = random.Random(seed)
    wiersze = [
        {"nazwa": nazwa, "dzial": dzial, "liczba": rng.randint(0, 25)}
        for nazwa, dzial in DOMYSLNE_TOWARY
    ]
    df = pd.DataFrame(wiersze, columns=["nazwa", "dzial", "liczba"])
    df["nazwa"] = df["nazwa"].astype(str)
    df["dzial"] = df["dzial"].astype(str)
    df["liczba"] = df["liczba"].astype(int)
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int, dzial: str | None = None) -> pd.DataFrame:
    """Zwraca nowy DataFrame po przyjęciu n sztuk towaru (nowe towary dopisuje przez pd.concat)."""
    if n <= 0:
        raise ValueError("Ilość przyjęcia musi być większa od 0.")

    czysta_nazwa = _normalizuj_nazwe(nazwa)
    nowy_df = df.copy()

    maska = nowy_df["nazwa"] == czysta_nazwa
    if maska.any():
        nowy_df.loc[maska, "liczba"] = nowy_df.loc[maska, "liczba"] + int(n)
        return nowy_df

    wybrany_dzial = (dzial or DZIALY_MAGAZYNU[0]).strip()
    if not wybrany_dzial:
        wybrany_dzial = DZIALY_MAGAZYNU[0]

    nowy_wiersz = pd.DataFrame(
        [{"nazwa": czysta_nazwa, "dzial": wybrany_dzial, "liczba": int(n)}]
    )
    return pd.concat([nowy_df, nowy_wiersz], ignore_index=True)


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zwraca nowy DataFrame po wydaniu n sztuk towaru; rzuca ValueError przy braku lub niedoborze."""
    if n <= 0:
        raise ValueError("Ilość wydania musi być większa od 0.")

    czysta_nazwa = _normalizuj_nazwe(nazwa)
    nowy_df = df.copy()

    maska = nowy_df["nazwa"] == czysta_nazwa
    if not maska.any():
        raise ValueError(f"Towar '{czysta_nazwa}' nie istnieje w magazynie.")

    obecny_stan = int(nowy_df.loc[maska, "liczba"].iloc[0])
    if obecny_stan < n:
        raise ValueError(
            f"Za mało towaru '{czysta_nazwa}': dostępnych {obecny_stan}, próba wydania {n}."
        )

    nowy_df.loc[maska, "liczba"] = obecny_stan - int(n)
    return nowy_df


def niskie_stany(df: pd.DataFrame, prog: int = 5) -> pd.DataFrame:
    """Zwraca kopię wierszy, których stan jest mniejszy lub równy progowi."""
    if prog < 0:
        raise ValueError("Próg stanu nie może być ujemny.")
    return df.loc[df["liczba"] <= prog].copy().reset_index(drop=True)


def podsumowanie_dzialow(df: pd.DataFrame) -> pd.DataFrame:
    """Zwraca łączną liczbę sztuk towarów w każdym dziale magazynu."""
    return (
        df.groupby("dzial", as_index=False)["liczba"]
        .sum()
        .sort_values("liczba", ascending=False)
        .reset_index(drop=True)
    )
