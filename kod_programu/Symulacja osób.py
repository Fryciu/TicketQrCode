""" 
    Apka pomiędzy pierwszą a drugą. Normalnie się z niej nie korzysta,
    to jest taka apka która ma pokazać działanie drugiej aplikacji.
    
    Polega ona na symulowaniu odpowiedzi ludzi do ankiety i robieniu na jej podstawie pliku excel.
    Plik ten nazywa się "Kuloteria.xlsx"
    
"""


import openpyxl
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from pathlib import Path


#Nazwy kolumn ---------------------------------------------------------------------------------------------
nazwa_kolumny_z_adresami_email = "Email"
nazwa_kolumny_z_ID_recenzenta = "ID z mapki/mapek labiryntu"
nazwa_kolumny_z_pytaniem_o_safari = "Jak ocenia Pan/Pani atrakcję safari bizon?"
nazwa_kolumny_z_pytaniem_o_palac = "Jak ocenia Pan/Pani atrakcję zwiedzanie pałacu?"
nazwa_kolumny_z_pytaniem_o_muzeum = "Jak ocenia Pan/Pani atrakcję zwiedzanie muzeum?"
nazwa_kolumny_z_pytaniem_o_labirynt_bukowy = "Jak ocenia Pan/Pani atrakcję labirynt bukowy?"
nazwa_kolumny_z_pytaniem_o_labirynt_kukurydziany = "Jak ocenia Pan/Pani atrakcję labirynt z kukurydzy?"
nazwa_tekstu_o_nie_korzystaniu_z_atrakcji = "Nie korzystałem"
nazwa_tekstu_o_hasło_z_krzyzówki = "Hasło z krzyżówki"
nazwa_kolumny_o_polecenie_miejsca = "Czy poleciłbyś Kurozwęki jako atrakcję turystyczną?"
nazwa_kolumny_o_czas = "Sygnatura czasowa" 
hasło_z_krzyżówki = "konie Arabskie"
nazwa_kolumny_o_regularne_przyjeżdżanie = "Który raz odwiedzasz Kurozwęki?" 
nazwa_kolumny_o_imię = "Imię"
nazwa_kolumny_o_nazwisko = "Nazwisko"
nazwa_kolumny_o_adres = "Adres (ulica, kod pocztowy, miejscowość)"
nazwa_kolumny_o_województwo = "Województwo"
nazwa_kolumny_o_telefon = "Telefon"

current_script_dir = Path(__file__).parent

#Nazwa excela z którego będą ściągane dane
ścieżka_arkusza = current_script_dir / "excele" / 'kuloteria.xlsx'

def random_date(start_date, end_date,numer_iteracji,nazwa_kolumny):
    delta = end_date - start_date
    random_seconds = random.randint(0, int(delta.total_seconds()))
    df.loc[numer_iteracji, nazwa_kolumny] = start_date + timedelta(seconds=random_seconds)

excel_workbook = openpyxl.load_workbook(ścieżka_arkusza, data_only=True)

excel_sheet = excel_workbook.active
lista_arkusza = []

liczba_osób_do_zasymulowania = 1000
liczba_liter_w_kodzie = 8

for row_index, row in enumerate(excel_sheet.iter_rows(values_only=True), start=1):
    lista_arkusza.append(list(row))
df = pd.DataFrame(lista_arkusza[1:], columns=lista_arkusza[0])  
#print(df)

print(df.index)

if len(df.index) < liczba_osób_do_zasymulowania:
    empty_rows = pd.DataFrame([[None] * len(df.columns)] * (liczba_osób_do_zasymulowania-1), columns=df.columns)
    # Żeby nie było błędu że wyjechaliśmy poza df to dodajemy puste pola
    df_with_empty_rows = pd.concat([df, empty_rows], ignore_index=True)
    df = df_with_empty_rows
print(df)

def symulacja_tekstu(numer_iteracji, nazwy_kolumn):
    for nazwa_kolumny in nazwy_kolumn:
        listaznaków = [chr(i) for i in range(48, 58)]  #generujemy litery i cyfry które nadają się na kod (łacińskie małe i duże i cyfry arabskie)
        for i in range(65, 91):
            listaznaków.append(chr(i))
        for i in range(97, 123):
            listaznaków.append(chr(i))

        #print("Lista znaków: ", listaznaków)
        #print("Liczba możliwych kombinacji: ", len(listaznaków)**liczba_liter_w_kodzie)
        word = []
        for j in range(liczba_liter_w_kodzie):
            word.append(listaznaków[np.random.randint(0, len(listaznaków)-1)])
        word = ''.join(map(str, word))
        df.loc[numer_iteracji, nazwa_kolumny] = word #oznacz jako false i usuń później

def symulacja_hasła(numer_iteracji, prawdopodobieństwo_dobrego_hasła):
    array = [0,1]
    weights = [1-prawdopodobieństwo_dobrego_hasła, prawdopodobieństwo_dobrego_hasła]
    chosen_number = random.choices(array, weights=weights, k=1)[0]
    if chosen_number:
        df.loc[numer_iteracji, nazwa_tekstu_o_hasło_z_krzyzówki] = "Konie Arabskie"
    else: 
        symulacja_tekstu(numer_iteracji=numer_iteracji, nazwy_kolumn=[nazwa_tekstu_o_hasło_z_krzyzówki])

def symulacja_ocen_atrakcji(numer_iteracji, nazwy_kolumn, rozkład = "Gaussa"):
    for nazwa_kolumny in nazwy_kolumn:
        
        if rozkład == "płaski":
            losowa_liczba = np.random.randint(1,12)
        if rozkład == "Gaussa":
            losowa_liczba = round(np.clip(np.random.normal(loc=5, scale=2), 1, 11))
        if losowa_liczba == 11:
            df.loc[numer_iteracji, nazwa_kolumny] = "Nie korzystałem"
        elif losowa_liczba in range(1,11):
            df.loc[numer_iteracji, nazwa_kolumny] = losowa_liczba
        else:
            print(losowa_liczba)
            raise ValueError("Jakimś cudem znalazła się tam liczba która nie powinna się tam znaleźć")

def symulacja_niestandardowych_ankiet(numer_iteracji, listy_odpowiedzi, nazwy_kolumn):  

    for i in range(len(listy_odpowiedzi)):
        lista_odpowiedzi = listy_odpowiedzi[i]
        nazwa_kolumny = nazwy_kolumn[i]   
        losowa_liczba = np.random.randint(0,len(lista_odpowiedzi))
        df.loc[numer_iteracji, nazwa_kolumny] = lista_odpowiedzi[losowa_liczba]

def symulacja_id(numer_iteracji, prawdopodobieństwo_dobrego_id):
    with open((current_script_dir / 'Kody.txt'), 'r') as file:
        lista_kodów = [line.strip() for line in file]
    array = [0,1]
    weights = [1-prawdopodobieństwo_dobrego_id, prawdopodobieństwo_dobrego_id]
    chosen_number = random.choices(array, weights=weights, k=1)[0]
    #print(numer_iteracji)
    if chosen_number:
        df.loc[numer_iteracji, nazwa_kolumny_z_ID_recenzenta] = lista_kodów[numer_iteracji]
        #print(lista_kodów[numer_iteracji])
    else: 
        symulacja_tekstu(numer_iteracji=numer_iteracji, nazwy_kolumn=[nazwa_kolumny_z_ID_recenzenta])



for i in range(liczba_osób_do_zasymulowania):
    random_date(numer_iteracji=i, start_date= datetime(2025,6,1,0,0,0), end_date=datetime(2025,9,30,23,59,59),nazwa_kolumny=nazwa_kolumny_o_czas)
    symulacja_hasła(numer_iteracji= i, prawdopodobieństwo_dobrego_hasła=0.7)
    symulacja_tekstu(numer_iteracji = i, nazwy_kolumn= [nazwa_kolumny_o_imię,
                                                        nazwa_kolumny_o_nazwisko,
                                                        nazwa_kolumny_o_adres,
                                                        nazwa_kolumny_z_adresami_email,
                                                        nazwa_kolumny_o_województwo,
                                                        nazwa_kolumny_o_telefon])
    symulacja_ocen_atrakcji(numer_iteracji=i, nazwy_kolumn=[nazwa_kolumny_z_pytaniem_o_labirynt_bukowy,
                                                            nazwa_kolumny_z_pytaniem_o_labirynt_kukurydziany,
                                                            nazwa_kolumny_z_pytaniem_o_muzeum,
                                                            nazwa_kolumny_z_pytaniem_o_palac,
                                                            nazwa_kolumny_z_pytaniem_o_safari])
    symulacja_niestandardowych_ankiet(numer_iteracji= i, 
                                      listy_odpowiedzi=[["Pierwszy", "Drugi", "Byłem/am już kilka razy", "Przyjeżdżam regularnie"], ["Tak", "Nie", "Nie wiem"]], 
                                      nazwy_kolumn=["Który raz odwiedzasz Kurozwęki?", "Czy poleciłbyś Kurozwęki jako atrakcję turystyczną?"])
    symulacja_id(numer_iteracji=i, prawdopodobieństwo_dobrego_id= 0.9)

df.to_excel(ścieżka_arkusza,index=False)
