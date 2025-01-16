import matplotlib.pyplot as plt
import openpyxl
import pandas as pd
import os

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

#Nazwa
ścieżka_arkusza = 'C:/Users/pagaf/OneDrive/Obrazy/Dokumenty/kuloteria.xlsx'
ścieżka_zapisywania_wykresu = "C:\\Users\pagaf\Pulpit\Projekty\Kurozwęki\kod qr\kod_programu\Wykresy"   
ścieżka_zapisywania_zwycięzców = "zwycięzcy_2024.xlsx" 
Ścieżka_pliku_z_klientami_na_przestrzeni_lat = "C:\\Users\pagaf\klienci_na_przestrzeni_lat.xlsx"  # Replace with your file path

liczba_zwycięzców = 3
Liczba_przecinków = 120
#-------------------------------------------------------------------------------------------------------------

excel_workbook = openpyxl.load_workbook(ścieżka_arkusza, data_only=True)
        
excel_sheet = excel_workbook.active
lista_arkusza = []

with open('C:\\Users\pagaf\Pulpit\Projekty\Kurozwęki\kod qr\kod_programu\Kody.txt', 'r') as file:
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

def diagram_atraction_maker(Nazwa_atrakcji,Nazwa_zapytania_o_kolumnę,save_path=ścieżka_zapisywania_wykresu, filename = None,show = 0, save = 1):
    if filename == None:
        filename = f"{Nazwa_atrakcji}"
    
    column_name = Nazwa_zapytania_o_kolumnę

    df[column_name] = df[column_name].replace(nazwa_tekstu_o_nie_korzystaniu_z_atrakcji, 11) #tutaj zamienia niekorzystanie z atrakcji na liczbę 11
    df[column_name] = pd.to_numeric(df[column_name], errors='coerce')  #żeby na pewno była to liczba

    
    counts = df[column_name].value_counts(sort=False)

    print(counts)
    all_categories = list(range(1, 12)) #tworzy listę od 0 do 11, gdzie 11 to opcja "nie korzystałem"
    counts = counts.reindex(all_categories, fill_value=0) #tak jakby ustawia liczby konkretnych ocen pod konkretne oceny
    print(counts)
    
       
    filtered_df = df[df[column_name] != 11]
    average = filtered_df[column_name].mean()
    used_count = len(filtered_df)  
   
    print(used_count)
    plt.figure(figsize=(16, 9)) 
    plt.text(
        7, 1.063*max(counts.values),  
        f"Liczba ocen (bez \"{nazwa_tekstu_o_nie_korzystaniu_z_atrakcji}\"): {used_count}",
        fontsize=12, color='black'
    )
    vote_counts = df[Nazwa_zapytania_o_kolumnę].value_counts()
    
    #print(vote_counts[str(2+1)])  
    for i in range(1,12):
        plt.text(
            x=i,  
            y=vote_counts[i] + 0.15,
            s=f"{vote_counts[i]}",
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
    
    if not pd.isna(average):
        plt.axvline(x=average, color='red', linestyle='--', linewidth=1.5, label=f"Średnia = {average:.2f}")
        plt.legend()
 

    if show:
        plt.show()
    if save:
        if filename is None:
            filename = f"{filename.replace(' ', '_')}.png"
        full_path = os.path.join(save_path, filename)
        plt.savefig(full_path, dpi=120)
        print(f"Wykres zapisany w: {full_path}")
    
def diagram_yes_no_percentage( 
    title="Polecenie Miejsca", 
    save_path=ścieżka_zapisywania_wykresu,  
    filename=None, 
    show=0, 
    save=1
):

    tekst_tak = "Tak"
    tekst_nie = "Nie"
    tekst_nie_wiem = "Nie wiem"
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
    bars = plt.bar(vote_counts.index, vote_counts.values, color=[kolor_tak,kolor_nie,kolor_nie_wiem], edgecolor="black")
    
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

    


diagram_atraction_maker(Nazwa_atrakcji = "Labirynt kukurydzy",
                        Nazwa_zapytania_o_kolumnę = nazwa_kolumny_z_pytaniem_o_labirynt_kukurydziany)

diagram_atraction_maker(Nazwa_atrakcji = "Labirynt bukowy",
                        Nazwa_zapytania_o_kolumnę = nazwa_kolumny_z_pytaniem_o_labirynt_bukowy)

diagram_atraction_maker(Nazwa_atrakcji = "Pałac",
                        Nazwa_zapytania_o_kolumnę = nazwa_kolumny_z_pytaniem_o_palac)

diagram_atraction_maker(Nazwa_atrakcji = "Safari bizon",
                        Nazwa_zapytania_o_kolumnę = nazwa_kolumny_z_pytaniem_o_safari)

diagram_atraction_maker(Nazwa_atrakcji = "Muzeum Cztery rodziny",
                        Nazwa_zapytania_o_kolumnę = nazwa_kolumny_z_pytaniem_o_muzeum)
diagram_yes_no_percentage()
how_often_do_you_come_graph()
#TODO Jeśli będzie taka potrzeba to można też zrobić żeby program ten robił jakieś zależności średnich ocen od temperatury na dworze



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
