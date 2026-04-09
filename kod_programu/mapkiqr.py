"""

Druga apka która po zakończeniu sezonu (bądź przy loterii) 
ma za zadanie przeanalizować zawartość wypełnionych kuponów.

---- 1.Modyfikafcja bazy danych ----- 
1.1. Eliminuje powtarzające się ID i maile wybierając ostatni los.
1.2. Sprawdza czy ID jest takie jak w pliku kody.txt, oraz czy hasło się zgadza

---- 2. Wizualizacja bazy danych -----
2.1 Sprawdzanie średniej oceny i tworzenie histogramu poszczególnych atrakcji.
2.2 Sprawdzanie częstotliwości przyjeżdżania (jak stałych klientów mamy)
2.3 Wizualizacja zależności między liczbą wypełnionych mapek a zadowoleniem klienta z obsługi

"""


import matplotlib.pyplot as plt
import openpyxl
import pandas as pd
import os
from pathlib import Path
from scipy.stats import pearsonr
import numpy as np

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
date_column_name = "Sygnatura czasowa" 
hasło_z_krzyżówki = "konie Arabskie"
nazwa_kolumny_o_regularne_przyjeżdżanie = "Który raz odwiedzasz Kurozwęki?" 
tekst_tak = "Tak"
tekst_nie = "Nie"
tekst_nie_wiem = "Nie wiem"

#Nazwa ścieżek
current_script_dir = Path(__file__).parent
ścieżka_arkusza = current_script_dir / "excele" / 'kuloteria.xlsx'
ścieżka_zapisywania_wykresu = current_script_dir / "Wykresy"
ścieżka_zapisywania_zwycięzców = current_script_dir / "excele" / "zwycięzcy_2024.xlsx" 
Ścieżka_pliku_z_klientami_na_przestrzeni_lat = current_script_dir / "excele" /"klienci_na_przestrzeni_lat.xlsx" 

liczba_zwycięzców = 3
Liczba_przecinków = 120
#-------------------------------------------------------------------------------------------------------------

excel_workbook = openpyxl.load_workbook(ścieżka_arkusza, data_only=True)
        
excel_sheet = excel_workbook.active
lista_arkusza = []

with open((current_script_dir / 'Kody.txt'), 'r') as file:
    lista_kodów = [line.strip() for line in file]

for row_index, row in enumerate(excel_sheet.iter_rows(values_only=True), start=1):
    lista_arkusza.append(list(row))
df = pd.DataFrame(lista_arkusza[1:], columns=lista_arkusza[0])  

def multiple_mails_and_IDs():
    new_rows = []
    rows_with_commas = df[df[nazwa_kolumny_z_ID_recenzenta].str.contains(',', na=False)] #To wsm jest podczęść df, która ma przecinek
    print("----------------")
    print(rows_with_commas)
    print("----------------")
    for i in range(len(rows_with_commas)):
        value_kodów = rows_with_commas.iloc[i][nazwa_kolumny_z_ID_recenzenta]
    
        if value_kodów.count(',') > Liczba_przecinków: 
            print(f"Rząd {i} z ilością przecinków większą niż {Liczba_przecinków} został pominięty")
            continue
        
        print(value_kodów)
        lista_kodów = value_kodów.split(", ")
        value_maili = rows_with_commas.iloc[i][nazwa_kolumny_z_adresami_email] #To jeszcze początek dodatkowej funkcjonalności. Chodzi w niej o to że maile unikalne zostawia, bo one będą wykorzystywane do marketingu
        print(value_maili)
        lista_maili = value_maili.split(", ")
        print(lista_kodów)
        
        for j in range(len(lista_kodów)):
            copy = rows_with_commas.iloc[i].copy()  
            copy[nazwa_kolumny_z_ID_recenzenta] = lista_kodów[j]  
            try:
                copy[nazwa_kolumny_z_adresami_email] = lista_maili[j]  
            except IndexError:
                copy[nazwa_kolumny_z_adresami_email] = lista_maili[len(lista_maili)-1]
                
            
            new_rows.append(copy)
        
    
    new_rows_df = pd.DataFrame(new_rows)
    print(new_rows_df)
    return new_rows_df



df= pd.concat([df, multiple_mails_and_IDs()], ignore_index=True) # tutaj dodajemy te wyodrębnione z przecinków maile
df = df[~df[nazwa_kolumny_z_ID_recenzenta].str.contains(',', na=False)] # a tutaj usuwamy wszystkie które w ID mają przecinek (bo wyodrębniliśmy)


def password_checker(df): # to sprawdza czy hasło z krzyżówki się zgadza
    filtered_df = df[df[nazwa_tekstu_o_hasło_z_krzyzówki].str.lower() == hasło_z_krzyżówki.lower()]
    df = filtered_df
    return df



def id_checker(): #Funkcja w skrócie ustawia wszystkie wartości które są różne od tych zapisanych w "lista_kodów" jako "false"
    validIDS = []
    validIDindex = []
    for index, row in df.iterrows():
        if df[nazwa_kolumny_z_ID_recenzenta][index] in lista_kodów: #jeśli prawidłowy
            #print("lol")
            #print(validIDS)
            if df[nazwa_kolumny_z_ID_recenzenta][index] in validIDS: #jeśli zapisany wcześniej
                sameiddate = validIDindex[validIDS.index(df[nazwa_kolumny_z_ID_recenzenta][index])] #znajdź index odpowiadający indexowi w df, dla którego ID recenzenta jest tym analizowanym
                #print(sameiddate)
                #print("O co chodzi")
                #print(validIDindex)
                if df[date_column_name][sameiddate] < df[date_column_name][index]: #sprawdź czy data kodu, który wcześniej trafił do validIDs jest mniejsza (wcześniejsza) od nowej, jeśli tak:
                    validIDS.remove(df[nazwa_kolumny_z_ID_recenzenta][sameiddate]) #usuń wcześniejsze ID z validIDS
                    validIDindex.remove(sameiddate) #usuń wcześniejszy index z validIDindex
                    df.loc[sameiddate, nazwa_kolumny_z_ID_recenzenta] = "false" #oznacz jako false i usuń później
                    validIDS.append(df[nazwa_kolumny_z_ID_recenzenta][index])
                    validIDindex.append(index)
                else:
                    df.loc[index, nazwa_kolumny_z_ID_recenzenta] = "false" #oznacz jako false i usuń później
            else: #jeśli nie zapisany
                validIDS.append(df[nazwa_kolumny_z_ID_recenzenta][index])
                validIDindex.append(index)
                #print("jestem") 
        else: #jeśli nie prawidłowy
            df.loc[index, nazwa_kolumny_z_ID_recenzenta] = "false" #oznacz jako false i usuń później


df = password_checker(df=df)
id_checker()
df = df[~(df[nazwa_kolumny_z_ID_recenzenta] == "false")] # a tu wszystkie false usuwamy
#print(df)


#----------------------------------------------------------------------------------------------------------------------------------------------------------------
#Funkcje do robienia wykresów w których ważne są same oceny, a nie daty


def diagram_of_rate_of_atractions_maker(Nazwa_atrakcji,
                                        Nazwa_zapytania_o_kolumnę,
                                        save_path=ścieżka_zapisywania_wykresu,
                                        filename=None,
                                        show=0,
                                        save=1):
    if filename is None:
        filename = f"{Nazwa_atrakcji}"
    
    column_name = Nazwa_zapytania_o_kolumnę

    # To zamienia "Nie wiem" na liczbę 11 żeby mogła być na histogramie
    df[column_name] = df[column_name].replace(nazwa_tekstu_o_nie_korzystaniu_z_atrakcji, 11)
    df[column_name] = pd.to_numeric(df[column_name], errors='coerce')

    counts = df[column_name].value_counts(sort=False)

    #Liczenie ile razy występuje liczba z listy "all_categories"
    all_categories = list(range(1, 12))
    counts = counts.reindex(all_categories, fill_value=0)

    # Nie branie 11 do średniej
    filtered_df = df[df[column_name] != 11]
    average = filtered_df[column_name].mean()
    used_count = len(filtered_df)

    plt.figure(figsize=(16, 9))
    
    # Tekst który mówi o tym ile osób skorzystało z danej atrakcji
    plt.text(
        7, 1.063 * max(counts.values),
        f"Liczba ocen (bez \"{nazwa_tekstu_o_nie_korzystaniu_z_atrakcji}\"): {used_count}",
        fontsize=12, color='black'
    )

    vote_counts = df[column_name].value_counts()

    # To odpowiada za te liczby nad kolumnami
    for i in range(1, 12):
        value = vote_counts.get(i, 0)  # Jeśli nie istnieje element w vote_counts to wtedy żeby przypisało mu wartość 0
        if value > 0: 
            plt.text(
                x=i,
                y=value + 0.15,
                s=f"{value}",
                ha="center",
                fontsize=12,
                color="black",
                fontweight="bold"
            )

    plt.bar(counts.index, counts.values, color='skyblue', edgecolor='black')
    plt.title(Nazwa_atrakcji)
    plt.xlabel("Oceny")
    plt.ylabel("Liczba ocen")
    plt.xticks(ticks=counts.index, labels=[str(i) for i in range(1, 11)] + [nazwa_tekstu_o_nie_korzystaniu_z_atrakcji])
    plt.grid(axis='y', linestyle='--', alpha=0.7)

    # Add vertical line for the average
    if not pd.isna(average):
        plt.axvline(x=average, color='red', linestyle='--', linewidth=1.5, label=f"Średnia = {average:.2f}")
        plt.legend()

    # Save or show the plot
    if show:
        plt.show()
    if save:
        if filename is None:
            filename = f"{filename.replace(' ', '_')}.png"
        full_path = os.path.join(save_path, filename)
        plt.savefig(full_path, dpi=120)
        print(f"Wykres zapisany w: {full_path}")

    df[column_name] = df[column_name].replace(11,nazwa_tekstu_o_nie_korzystaniu_z_atrakcji)

    
def diagram__of_rates_of_yes_or_no_percentage( 
    title="Polecenie Miejsca", 
    save_path=ścieżka_zapisywania_wykresu,  
    filename=None, 
    show=0, 
    save=1
):

    kolor_tak = "green"
    kolor_nie = "red"
    kolor_nie_wiem = "gray"    
    if filename == None:
        filename = f"{title}"
    
    vote_counts = df[nazwa_kolumny_o_polecenie_miejsca].value_counts()

    
    vote_counts = vote_counts.reindex([tekst_tak, tekst_nie, tekst_nie_wiem], fill_value=0)
    counts = df[nazwa_kolumny_o_polecenie_miejsca].value_counts(sort=False)

    
    total_votes = vote_counts.sum()
    if total_votes > 0:
        percentage_tak = (vote_counts[tekst_tak] / total_votes) * 100
        percentage_nie = (vote_counts[tekst_nie] / total_votes) * 100
        percentage_niewiem = (vote_counts[tekst_nie_wiem] / total_votes) * 100
    else:
        percentage_tak = 0.0
        percentage_nie = 0.0
        percentage_niewiem = 0.0

    
    plt.figure(figsize=(10, 6))
    plt.bar(vote_counts.index, vote_counts.values, color=[kolor_tak,kolor_nie,kolor_nie_wiem], edgecolor="black")
    
    def tekst_function(tekst,kolor,index,procent):
        plt.text(
            x=index,  
            y=vote_counts[tekst] + (total_votes * 0.02),  
            s=f"{procent:.2f}%",
            ha="center",
            fontsize=12,
            color=kolor,
            fontweight="bold",
        )
    
    tekst_function(tekst=tekst_tak, kolor=kolor_tak,index=0,procent=percentage_tak)
    tekst_function(tekst=tekst_nie, kolor=kolor_nie,index=1,procent=percentage_nie)
    tekst_function(tekst=tekst_nie_wiem, kolor=kolor_nie_wiem,index=2,procent=percentage_niewiem)
    
    max_count = counts.max()
    print("max count",max_count)
    print(counts)
    if max_count == None:
        max_count = 0
    print(max_count)
    plt.ylim(0, max_count * 1.1+0.1)

    
    plt.title(f"{title}")
    plt.xlabel("Odpowiedź")
    plt.ylabel("Ilość")
    plt.grid(axis="y", linestyle="--", alpha=0.7)

    
    if show:
        plt.show()

    if save:
        if filename is None:
            filename = f"{title.replace(' ', '_')}.png"
        full_path = os.path.join(save_path, filename)
        plt.savefig(full_path, dpi=120)
        print(f"Wykres zapisany w: {full_path}")


def how_often_do_you_come_graph( 
    title="Jak często ktoś przyjeżdża", 
    save_path=ścieżka_zapisywania_wykresu,  
    filename=None, 
    show=0, 
    save=1
):
    tekst_pierwszego_razu = "Pierwszy"
    tekst_drugiego_razu = "Drugi"
    tekst_kilkukrotnego_razu = "Byłem/am już kilka razy"
    tekst_częstego_razu = "Przyjeżdżam regularnie"
    kolor_pierwszego_razu = "brown"
    kolor_drugiego_razu = "gray"
    kolor_kilkukrotnego_razu = "gold"
    kolor_częstego_razu = "darkblue"

    if filename == None:
        filename = f"{title}"
    
    vote_counts = df[nazwa_kolumny_o_regularne_przyjeżdżanie].value_counts()

    
    vote_counts = vote_counts.reindex([tekst_pierwszego_razu, tekst_drugiego_razu, tekst_kilkukrotnego_razu, tekst_częstego_razu], fill_value=0)
    counts = df[nazwa_kolumny_o_regularne_przyjeżdżanie].value_counts(sort=False)

    
    total_votes = vote_counts.sum()
    if total_votes > 0:
        percentage_raz = (vote_counts[tekst_pierwszego_razu] / total_votes) * 100
        percentage_dwa = (vote_counts[tekst_drugiego_razu] / total_votes) * 100
        percentage_kilka = (vote_counts[tekst_kilkukrotnego_razu] / total_votes) * 100
        percentage_często = (vote_counts[tekst_częstego_razu] / total_votes) * 100

    else:
        percentage_raz = 0.0
        percentage_dwa = 0.0
        percentage_kilka = 0.0
        percentage_często = 0.0

    plt.figure(figsize=(10, 6))
    plt.bar(vote_counts.index, vote_counts.values, color=[kolor_pierwszego_razu,kolor_drugiego_razu, kolor_kilkukrotnego_razu, kolor_częstego_razu], edgecolor="black")

    def tekst_function(tekst,kolor,index,procent):
        plt.text(
            x=index,  
            y=vote_counts[tekst] + 0.5,  
            s=f"{procent:.2f}%",
            ha="center",
            fontsize=12,
            color=kolor,
            fontweight="bold",
        )

    tekst_function(tekst=tekst_pierwszego_razu, kolor=kolor_pierwszego_razu,index=0,procent=percentage_raz)
    tekst_function(tekst=tekst_drugiego_razu, kolor=kolor_drugiego_razu,index=1,procent=percentage_dwa)
    tekst_function(tekst=tekst_kilkukrotnego_razu, kolor=kolor_kilkukrotnego_razu,index=2,procent=percentage_kilka)
    tekst_function(tekst=tekst_częstego_razu, kolor=kolor_częstego_razu,index=3,procent=percentage_często)
    max_count = counts.max()
    plt.ylim(0, max_count * 1.1)
    
    plt.title(f"{title}")
    plt.xlabel("Odpowiedź")
    plt.ylabel("Ilość")
    plt.grid(axis="y", linestyle="--", alpha=0.7)

    if show:
        plt.show()
    
    if save:
        if filename is None:
            filename = f"{title.replace(' ', '_')}.png"
        
        full_path = os.path.join(save_path, filename)
        plt.savefig(full_path, dpi=120)
        print(f"Wykres zapisany w: {full_path}")


diagram_of_rate_of_atractions_maker(Nazwa_atrakcji = "Labirynt kukurydzy",
                        Nazwa_zapytania_o_kolumnę = nazwa_kolumny_z_pytaniem_o_labirynt_kukurydziany)

diagram_of_rate_of_atractions_maker(Nazwa_atrakcji = "Labirynt bukowy",
                        Nazwa_zapytania_o_kolumnę = nazwa_kolumny_z_pytaniem_o_labirynt_bukowy)

diagram_of_rate_of_atractions_maker(Nazwa_atrakcji = "Pałac",
                        Nazwa_zapytania_o_kolumnę = nazwa_kolumny_z_pytaniem_o_palac)

diagram_of_rate_of_atractions_maker(Nazwa_atrakcji = "Safari bizon",
                        Nazwa_zapytania_o_kolumnę = nazwa_kolumny_z_pytaniem_o_safari)

diagram_of_rate_of_atractions_maker(Nazwa_atrakcji = "Muzeum Cztery rodziny",
                        Nazwa_zapytania_o_kolumnę = nazwa_kolumny_z_pytaniem_o_muzeum)
diagram__of_rates_of_yes_or_no_percentage()
how_often_do_you_come_graph()

#-----------------------------------------------------------------------------------------------------------------------------------------------------------

def analyze_and_plot(attraction_column,
                    tytul="labirynt bukowy",
                    color="blue",
                    save_path=ścieżka_zapisywania_wykresu,  
                    filename=None,
                    show=0, 
                    save=1,
                    polyfitt=True,
                    degree_of_polynomial=3,
                    corefficient=True,
                    error_bar=True,
                    usuwanie_podejrzanych_punktów=True,
                    liczba_odchyleń = 1,
                    show_eq = False,
                    df = df):
    df[attraction_column] = df[attraction_column].replace(nazwa_tekstu_o_nie_korzystaniu_z_atrakcji,11)
    # Upewnij się że w kolumnie "sygnatura czasowa" na pewno jest wartość czasu
    df[date_column_name] = pd.to_datetime(df[date_column_name])
    # Różnica jest taka, że tu jest tylko data bez godziny wysłania
    df['Date'] = df[date_column_name].dt.date
    
    # Liczba osób dla tej samej daty
    attendance_counts = df['Date'].value_counts()

    # 
    df['People on Date'] = df['Date'].map(attendance_counts)

    print(df["People on Date"])

    if attraction_column == nazwa_kolumny_o_polecenie_miejsca:
        mapping = {tekst_tak: 1, tekst_nie_wiem: 0.5, tekst_nie: 0}
        df['punkty'] = df[attraction_column].map(mapping)
        grouped = df.groupby('People on Date')['punkty'].mean()
        error = liczba_odchyleń*df.groupby('People on Date')['punkty'].std() 
        
    else:
        filtered_df = df[df[attraction_column] != 11]
        grouped = filtered_df.groupby('People on Date')[attraction_column].mean()
        error = liczba_odchyleń*filtered_df.groupby('People on Date')[attraction_column].std()  

    # Błąd standardowy
    error /= np.sqrt(attendance_counts[grouped.index].values)

    # Linia trendu
    if polyfitt:
        coeffs = np.polyfit(grouped.index, grouped.values, degree_of_polynomial)
        poly = np.poly1d(coeffs)
        y_pred = poly(grouped.index)
        # Usuwanie podejrzanych punktów jeśli tak chcemy
        if usuwanie_podejrzanych_punktów:
            mask = np.abs(grouped.values - y_pred) <= error
            grouped = grouped[mask]
            error = error[mask]
            y_pred = y_pred[mask]


            coeffs = np.polyfit(grouped.index, grouped.values, degree_of_polynomial)
            poly = np.poly1d(coeffs)
            y_pred = poly(grouped.index)

        # R^2
        ss_total = np.sum((grouped.values - np.mean(grouped.values)) ** 2)
        ss_residual = np.sum((grouped.values - y_pred) ** 2)
        r2 = 1 - (ss_residual / ss_total)

        
    plt.close("all")
    plt.figure(figsize=(10, 6))

    # słupki błędu
    if error_bar:
        plt.errorbar(grouped.index, grouped.values, yerr=error, fmt='o', 
                     color=color, capsize=5, label=f'{attraction_column} (średnia z błędem)')
    else:
        plt.scatter(grouped.index, grouped.values, color=color, label=attraction_column)
    
    plt.title(f'Punkty zależności oceny atrakcji {tytul} od liczby osób w ciągu jednego dnia')
    plt.xlabel('Liczba ludzi w ciągu jednego dnia')
    plt.ylabel('Średnia ocena przypadająca na daną liczbę osób w ciągu dnia')
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.xticks(range(min(attendance_counts), max(attendance_counts) + 1, 
                     (max(attendance_counts) - min(attendance_counts) + 11) // 20))
    plt.tight_layout()

    # Add polynomial fitting
    if polyfitt:
        if show_eq:
            equation_parts = [f"{coeff:.3f}x^{i}" for i, coeff in enumerate(reversed(coeffs))]
            equation_text = " + ".join(equation_parts).replace("+ -", "- ") # To jest do pisania równania, ale brzydko to wyglądało, a analiza raczej tam ma być taka jakościowa
            equation_text = f"y = {equation_text}"


            plt.plot(sorted(grouped.index), 
                     poly(sorted(grouped.index)), 
                     linestyle="--",
                     label=f'Dopasowanie wielomianu: {equation_text} (stopień={degree_of_polynomial}) z $R^2$={r2:.4f}', 
                    color='red')
        else:
            plt.plot(sorted(grouped.index), 
                     poly(sorted(grouped.index)), 
                     linestyle="--",
                     label=f'Dopasowanie wielomianu (stopień={degree_of_polynomial}) z $R^2$={r2:.4f}', 
                    color='red')


    # Ze współczynnika korelacji też nie korzystałem
    if corefficient:
        correlation_coefficient, p_value = pearsonr(grouped.index, grouped.values)
        print("Correlation Coefficient:", correlation_coefficient)
        
    plt.legend()

    if show:
        plt.show()

    if save:
        if filename is None:
            filename = f"{tytul.replace(' ', '_')}_w_zależności_od_liczby_osób.png"
        
        full_path = os.path.join(save_path, filename)
        plt.savefig(full_path, dpi=120)
        print(f"Wykres zapisany w: {full_path}")

    df = df.loc[:, ~df.columns.str.contains("^Unnamed")]
    df.drop(columns= ['Date', 'People on Date', 'punkty'], errors='ignore', inplace=True)
    df[attraction_column] = df[attraction_column].replace(11,nazwa_tekstu_o_nie_korzystaniu_z_atrakcji)

analyze_and_plot(attraction_column=nazwa_kolumny_z_pytaniem_o_labirynt_bukowy,tytul="labirynt bukowy", color="green",corefficient=False)
analyze_and_plot(attraction_column=nazwa_kolumny_z_pytaniem_o_labirynt_kukurydziany,tytul="labirynt kukurydziany", color="gold",corefficient=False)
analyze_and_plot(attraction_column=nazwa_kolumny_z_pytaniem_o_palac,tytul="Pałac", color="deeppink",corefficient=False)
analyze_and_plot(attraction_column=nazwa_kolumny_z_pytaniem_o_safari,tytul="Safari", color="brown",corefficient=False)
analyze_and_plot(attraction_column=nazwa_kolumny_z_pytaniem_o_muzeum,tytul="Muzeum", color="red",corefficient=False)
analyze_and_plot(attraction_column=nazwa_kolumny_o_polecenie_miejsca,tytul="Polecenie miejsca", color="red",corefficient=False)


#-----------------------------------------------------------------------------------------------------------------------------------------------------------
#Tu są losowani i zapisywani zwycięzcy
lista_zwycięzców = []
liczba_zwycięzców = min(liczba_zwycięzców, len(df))
while len(lista_zwycięzców) < liczba_zwycięzców:
    random_row = df.sample(n=1)
    row_index = random_row.index[0]
    if row_index not in lista_zwycięzców:
        lista_zwycięzców.append(row_index)

zwycięzcy_rows = df.loc[lista_zwycięzców]

zwycięzcy_rows.to_excel(ścieżka_zapisywania_zwycięzców, index=False)
print(f"Zwycięzcy zapisani do: {ścieżka_zapisywania_zwycięzców}")

#Tu są zapisywani wszyscy "poprawni klienci" do bazy danych klientów na przestrzeni lat.
df2 = pd.read_excel(Ścieżka_pliku_z_klientami_na_przestrzeni_lat)

combined_df = pd.concat([df2, df], ignore_index=True)

output_file_path = Ścieżka_pliku_z_klientami_na_przestrzeni_lat 
combined_df.to_excel(output_file_path, index=False)

print(f"Klieci zapisani do {output_file_path}")