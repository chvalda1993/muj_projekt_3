# Scraper volebních výsledků – Poslanecká sněmovna 2017

Tento projekt slouží ke stažení a zpracování výsledků voleb do Poslanecké sněmovny ČR z roku 2017.
Skript stahuje data z webu https://www.volby.cz a ukládá výsledky hlasování pro všechny obce
zvoleného územního celku do CSV souboru.

## Autor
- Klára Chvalinová  
- Engeto Online Python Akademie – Projekt 3

## Popis projektu
Skript:
- načte URL územního celku z příkazové řádky,
- získá seznam obcí v daném územním celku,
- pro každou obec stáhne detailní výsledky hlasování,
- uloží souhrnná data (voliči, obálky, platné hlasy a hlasy pro strany) do CSV souboru.

## Instalace
Projekt je doporučeno spouštět ve virtuálním prostředí.

Nainstalujte potřebné knihovny pomocí souboru `requirements.txt`:

pip install -r requirements.txt

## Spuštění programu
Program se spouští ze složky projektu pomocí dvou argumentů:

1. URL územního celku
2. název výstupního CSV souboru

Pozor: URL musí být zadána v uvozovkách, protože obsahuje znak `&`.

### Obecné spuštění
python main.py "URL_UZEMNIHO_CELKU" "vystup.csv"

### Příklad
python main.py "https://www.volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=14&xnumnuts=8106" "vysledky.csv"

## Výstup
Výstupem programu je CSV soubor obsahující:
- kód obce
- název obce
- počet voličů v seznamu
- počet vydaných obálek
- počet platných hlasů
- počet hlasů pro jednotlivé kandidující strany
