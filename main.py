"""
main.py: třetí projekt do Engeto Online Python Akademie

author: Klára Chvalinová
email: klarachvalinova@seznam.cz
"""

import csv
import sys
import requests
from bs4 import BeautifulSoup as bs, Tag

zakladni_url = "https://www.volby.cz/pls/ps2017nss/"

def ziskej_argumenty() -> tuple[str, str]:
    """Načte a ověří argumenty z příkazové řádky (URL, název CSV)."""
    if len(sys.argv) != 3:
        print("Nesprávný počet argumentů. Zadejte název územního celku a název souboru," \
        "do kterého chcete výsledky uložit, v tomto pořadí")
        sys.exit(1)
    
    url = sys.argv[1]
    nazev_souboru = sys.argv[2]

    if not url.startswith("https://www.volby.cz/pls/ps2017nss/") or not nazev_souboru.lower().endswith(".csv"):
        print("Chybné argumenty: použij <URL z volby.cz> <vystup.csv>.")
        sys.exit(1)

    return url, nazev_souboru

def nacti_obsah_stranky(url: str) -> str:
    """Stáhne HTML stránky (územní celek) a vrátí jej jako text."""
    response = requests.get(url)
    if not response.ok:
        print("Nedostupný HTML objekt")
        sys.exit()
    else:
        return response.text

def ziskej_odkaz_obce(soup: bs) -> list[Tag] | None:
    """Vrátí řádky (<tr>) s obcemi z tabulek na stránce územního celku."""
    all_tables = soup.find_all("table", class_="table")
    if not all_tables:
        print("Nenašla jsem žádnou tabulku s class 'table'")
        return None
    
    radky_obci = []
    for table in all_tables:
        for tr in table.find_all("tr"):
            td_cislo = tr.find("td", class_="cislo")
            if td_cislo is None:
                continue
            if td_cislo.find("a") is None:
                continue
            radky_obci.append(tr)
            
    return radky_obci

def rozparsuj_radek_obce(radek: Tag) -> tuple[str, str, str] | None:
    """Z řádku tabulky obce vytáhne kód obce, název a relativní odkaz na detail."""
    td_cislo = radek.find("td", class_="cislo")
    if td_cislo is None:
        return None

    a_tag = td_cislo.find("a")
    if a_tag is None:
        return None

    kod_obce = a_tag.get_text(strip=True)
    odkaz_detail = a_tag.get("href")

    bunky = radek.find_all("td")
    if len(bunky) < 2:
        return None
    nazev_obce = bunky[1].get_text(strip=True)

    return kod_obce, nazev_obce, odkaz_detail

def nacti_stranku_obce(url: str) -> str:
    """Stáhne HTML detailu obce a vrátí jej jako text."""
    response = requests.get(url)
    if not response.ok:
        print("Nedostupný HTML objekt")
        sys.exit()
    else:
        return response.text
    
def rozparsuj_souhrn_obce(tabulka_souhrn: Tag) -> tuple[str | None, str | None, str | None]:
    """Z tabulky souhrnu obce vrátí (voliči, obálky, platné hlasy)."""
    for radek in tabulka_souhrn.find_all("tr"):
        bunky = radek.find_all("td")
        if bunky:
            volici_v_seznamu = bunky[3].get_text(strip=True).replace("\xa0", "") # odstraní &nbsp; v tisících
            vydane_obalky = bunky[4].get_text(strip=True).replace("\xa0", "") # odstraní &nbsp; v tisících
            platne_hlasy = bunky[7].get_text(strip=True).replace("\xa0", "") # odstraní &nbsp; v tisících
            return volici_v_seznamu, vydane_obalky, platne_hlasy
        
    return None, None, None

def rozparsuj_strany_obce(soup: bs) -> dict[str, str]:
    """Z HTML obce vytáhne hlasy pro všechny strany (sloučí část 1 + část 2)."""
    tabulky = soup.find_all("table")
    vysledky = {}

    for tabulka in tabulky:
        hlavicky = [th.get_text(strip=True) for th in tabulka.find_all("th")]
        hlavicka_text = " ".join(hlavicky).lower()

        if "strana" in hlavicka_text and "hlas" in hlavicka_text:
            for radek in tabulka.find_all("tr"):
                bunky = radek.find_all("td")
                if len(bunky) >= 3:
                    nazev_strany = bunky[1].get_text(strip=True)
                    hlasy = bunky[2].get_text(strip=True).replace("\xa0", "") # odstraní &nbsp; v tisících
                    if nazev_strany:
                        vysledky[nazev_strany] = hlasy

    if not vysledky:
        print("Nenalezena tabulka se stranami.")
    return vysledky    

def zpracuj_detail_obce(html: str) -> tuple[str, str, str, dict[str, str]]:
    """Z detailu obce vrátí (voliči, obálky, platné hlasy, hlasy pro strany)."""
    soup = bs(html, "html.parser")
    tabulky_na_strance = soup.find_all("table")
    tabulka_souhrn = tabulky_na_strance[0]

    volici, obalky, platne = rozparsuj_souhrn_obce(tabulka_souhrn)
    strany = rozparsuj_strany_obce(soup)

    if volici is None:
        print("Nenalezena data o voličích.")
        sys.exit()

    return volici, obalky, platne, strany

def zpracuj_obec(kod: str, nazev: str, relativni_odkaz: str):
    """Zpracuje jednu obec (stáhne detail, vytáhne souhrn i strany) a vrátí data."""
    plna_url = zakladni_url + relativni_odkaz
    html = nacti_stranku_obce(plna_url)
    volici, obalky, platne, strany = zpracuj_detail_obce(html)
    return kod, nazev, volici, obalky, platne, strany

def zpracuj_stranku_uzemniho_celku(html: str):
    """Z územního celku vrátí seznam obcí jako (kód, název, relativní odkaz)."""
    parsovany_text_celku = bs(html, "html.parser")
    radky_obci = ziskej_odkaz_obce(parsovany_text_celku)
    if radky_obci is None:
        print("Nenalezeny žádné obce.")
        return None

    seznam_vysledku = []
    for radek in radky_obci:
        vysledek = rozparsuj_radek_obce(radek)
        if vysledek is None:
            continue

        kod, nazev, odkaz = vysledek
        seznam_vysledku.append((kod, nazev, odkaz))
    
    return seznam_vysledku

def uloz_do_csv(nazev_souboru, radky, strany_sloupce) -> None:
    """Uloží výsledky do souboru CSV ve společné hlavičce (souhrn + všechny strany)."""
    hlavicka = ["kod_obce", "nazev_obce", "volici_v_seznamu", "vydane_obalky", "platne_hlasy"] + strany_sloupce
    with open(nazev_souboru, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(hlavicka)

        for kod, nazev, volici, obalky, platne, strany in radky:
            radek = [kod, nazev, volici, obalky, platne]
            for s in strany_sloupce:
                radek.append(strany.get(s, "0"))
            writer.writerow(radek)

def main() -> None:
    """Hlavní běh programu: načte obce, stáhne detaily a uloží CSV."""
    url, nazev_souboru = ziskej_argumenty()
    obsah = nacti_obsah_stranky(url)
    obce = zpracuj_stranku_uzemniho_celku(obsah)
    if not obce:
        print("Nepodařilo se získat seznam obcí.")
        sys.exit(1)

    vsechny_strany = set()
    vysledky = []

    for kod, nazev, rel_odkaz in obce:
        kod, nazev, volici, obalky, platne, strany = zpracuj_obec(kod, nazev, rel_odkaz)
        vysledky.append((kod, nazev, volici, obalky, platne, strany))
        vsechny_strany.update(strany.keys())

    strany_sloupce = sorted(vsechny_strany)
    uloz_do_csv(nazev_souboru, vysledky, strany_sloupce)

if __name__ == "__main__":
    main()
