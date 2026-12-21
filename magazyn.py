from __future__ import annotations

import random
import pandas as pd

# Przykładowe nazwy towarów dla wariantu: magazyn części elektronicznych (7 pozycji)
DOMYSLNE_TOWARY: list[str] = [
    "Rezystor 10k SMD",
    "Kondensator 100uF",
    "Mikrokontroler ESP32",
    "Czujnik temperatury BME280",
    "Przewód USB-C 1m",
    "Zasilacz 24V 5A",
    "Przekaźnik SSR",
]


def _normalizuj_nazwe(nazwa: str) -> str:
    """Usuwa zbędne spacje z nazwy towaru i sprawdza, czy nie jest pusta."""
    czysta = nazwa.strip()
    if not czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    return czysta


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje powtarzalny DataFrame z początkowymi stanami magazynowymi."""
    rng = random.Random(seed)
    wiersze = [
        {"nazwa": nazwa, "liczba": rng.randint(0, 25)}
        for nazwa in DOMYSLNE_TOWARY
    ]
    df = pd.DataFrame(wiersze, columns=["nazwa", "liczba"])
    df["nazwa"] = df["nazwa"].astype(str)
    df["liczba"] = df["liczba"].astype(int)
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zwraca nowy DataFrame po przyjęciu n sztuk towaru (dopisywanie przez pd.concat)."""
    if n <= 0:
        raise ValueError("Ilość przyjęcia musi być większa od 0.")

    czysta_nazwa = _normalizuj_nazwe(nazwa)
    nowy_df = df.copy()

    maska = nowy_df["nazwa"] == czysta_nazwa
    if maska.any():
        nowy_df.loc[maska, "liczba"] = nowy_df.loc[maska, "liczba"] + int(n)
        return nowy_df

    nowy_wiersz = pd.DataFrame([{"nazwa": czysta_nazwa, "liczba": int(n)}])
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
    """Dodatkowa funkcja: zwraca kopię wierszy, których stan jest mniejszy lub równy progowi."""
    if prog < 0:
        raise ValueError("Próg stanu nie może być ujemny.")
    return df.loc[df["liczba"] <= prog].copy().reset_index(drop=True)
