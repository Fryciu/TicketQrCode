""" 
Pierwsza apka. Polega ona na robieniu kodów
które będą ważne żeby zidentyfikować czy osoba która podaje dane robi to tylko raz.

Apka ta robi również mapki z gotowego pliku graficznego. 


----------- WAŻNE --------------
Jak widzisz:

link_do_ankiety = "https://docs.google.com/forms/d/e/1FAIpQLSejv2N_A6uIH3XkTNPhH0jM5XaoVmqx8Q8q06JwIdFZWVoLdQ/viewform?usp=pp_url&" 

To to co jest w cudzysłowiu w tej linijce to link do ankiety. 
Chociaż tak na dobrą sprawę, powinno się do tego przechodzić od Google Forms, to nie ważne, może to jednak nie aż tak ważne.
"""
import numpy as np
import qrcode
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

#customowy bilet 
liczba_kodów = 10000
liczba_liter_w_kodzie = 8
liczba_biletów = 10 #Można ustawić

#do tworzenia customowych linków
link_do_ankiety = "https://docs.google.com/forms/d/e/1FAIpQLSejv2N_A6uIH3XkTNPhH0jM5XaoVmqx8Q8q06JwIdFZWVoLdQ/viewform?usp=pp_url&"
idpytania = "entry.429579277"


#Nazwy plików
nazwa_biletu_bez_qr = "mapka_nowa"
nazwa_pliku_eksportowanego = "bilet"

#edytowanie qr
odwrotnie_proporcjonalna_skala_zdjęcia = 3
pozycja_x_kodu_qr = 860
pozycja_y_kodu_qr = 1230
czy_dajemy_obrazek = True
liczba_pixeli_w_osi_x = 300
liczba_pixeli_w_osi_y = 300



#pozycjonowanie kodu
pozycja_x_kodu_tekstowego = 950
pozycja_y_kodu_tekstowego = 1630



#------------------------------------------------------------------------------------------------------------------------------
current_script_dir = Path(__file__).parent

# Construct the path to the `kodyqr` folder
adres_zapisania_kodów_qr = current_script_dir / "kodyqr"
#ścieżka zapisu

#ścieżki odczytu
ścieżka_zdjęcia_kukurydzy = current_script_dir.parent / "grafika" / "ikona_kukurydzy_do_kodu_qr.png"
ścieżka_biletu_bez_qr = current_script_dir.parent / "grafika"

if liczba_biletów > liczba_kodów:
    raise ValueError("Drukujesz więcej biletów niż jest kodów. Powodowałoby to drukowanie biletów, które są nie ważne. Zmień zmienne liczba_biletów " +
                      "i liczba_kodów, tak aby zmienna \" liczba_biletów \" była mniejsza bądź równa zmiennej \" liczba_kodów\" ")

listaznaków = [chr(i) for i in range(48, 58)]  #generujemy litery i cyfry które nadają się na kod (łacińskie małe i duże i cyfry arabskie)
for i in range(65, 91):
    listaznaków.append(chr(i))
for i in range(97, 123):
    listaznaków.append(chr(i))

#Printujemy jakie znaki są użyte i ile kombinacji można nimi ułożyć
print("Lista znaków: ", listaznaków)
print("Liczba możliwych kombinacji: ", len(listaznaków)**liczba_liter_w_kodzie)
print("Prawdopodobieństwo zgadnięcia hasła", liczba_kodów/(len(listaznaków)**liczba_liter_w_kodzie))


hasła = []
for i in range(liczba_kodów):
    word = []
    for j in range(liczba_liter_w_kodzie):
        word.append(listaznaków[np.random.randint(0, len(listaznaków)-1)])
    word = ''.join(map(str, word))
    #print(word)
    if word in hasła:
        i -= 1
        #print("działa")
    else:
        hasła.append(word)
#print(hasła)

with open((current_script_dir / 'Kody.txt'), 'w') as file: #zapisuje do pliku Kody.txt
    for item in hasła:
        file.write(item + '\n')


def generate_qr_with_center_image(position_x_of_qr, 
                                  position_y_of_qr,
                                  position_x_of_code, 
                                  position_y_of_code,
                                  image_scale_divider = 4, #NOTE wartości "image_scale_divider" muszą być całkowite
                                scale_x = liczba_pixeli_w_osi_x,
                                scale_y = liczba_pixeli_w_osi_y,
                                qr_dots_color = "black", 
                                qr_bg_color= "white", 
                                image_bool = 1): 
    ścieżka_biletu_bez_qr_w_funkcji = ścieżka_biletu_bez_qr / (f"{nazwa_biletu_bez_qr}"+ ".png")     
    
    for i in range(liczba_biletów):
        qr = qrcode.QRCode(
            version=5,  
            error_correction=qrcode.constants.ERROR_CORRECT_H,  
            box_size=10,
            border=4,
        )
        link = link_do_ankiety + idpytania + "=" + hasła[i] 
        output_path = adres_zapisania_kodów_qr  / (f"{nazwa_pliku_eksportowanego}" + str(i) + ".png")

        qr.add_data(link)
        qr.make(fit=True)

        # Stworzenie obrazu kodu QR
        qr_img = qr.make_image(fill_color=qr_dots_color, back_color=qr_bg_color).convert('RGB')

        if image_bool:
            # środek obrazu
            center_img = Image.open(ścieżka_zdjęcia_kukurydzy)

            center_img_size = min(qr_img.size) //image_scale_divider  # Skalowanie kukurydzy w środku ekranu
            center_img = center_img.resize((center_img_size, center_img_size))

            # Obliczanie pozycji w środku kodu qr
            pos = ((qr_img.size[0] - center_img_size) // 2, (qr_img.size[1] - center_img_size) // 2)

            # wklejanie customowego zdjęcia w kodzie qr
            qr_img.paste(center_img, pos)
        background = Image.open(ścieżka_biletu_bez_qr_w_funkcji)  # Tło złożone z reszty biletu
        #myFont = ImageFont.truetype('FreeMono.ttf', 65)
        myFont = ImageFont.load_default(size=32)
        I1 = ImageDraw.Draw(background)
 
        I1.text((position_x_of_code, position_y_of_code), hasła[i],font=myFont, fill=(255, 255, 255))
        #I1.text((po,1034), "nice Car",font=myFont, fill=(0, 0, 0))

        # Skalowanie kodu qr
        qr_code_size = (scale_x, scale_y)  
        qr_img = qr_img.resize(qr_code_size)

        # Definiowanie pozycji i wklejanie kodu qr na bilet
        position = (position_x_of_qr, position_y_of_qr)  # Koordynaty kodu qr wklejonego na zdjęcie, a konkretniej jego lewego górnego rogu.
        background.paste(qr_img, position)

        # Zapisanie zdjęcia
        background.save(output_path) 

        

def generate_qr_sheet(data_list, file_name="qr_codes_sheet.pdf", qr_size=300, margin=30):
    """
    Tworzy arkusz z kodami QR na kartce A4 (210x297 mm).
    
    Parametery:
    - data_list: Lista tekstów/URLi do osadzenia w kodach QR.
    - file_name: Nazwa pliku wyjściowego (PDF).
    - qr_size: Rozmiar każdego kodu QR w pikselach (szerokość i wysokość).
    - margin: Odstęp między kodami QR w pikselach.
    """
    # Ustawienia strony A4 w pikselach (300 DPI)
    page_width, page_height = 2480, 3508  # A4 (210x297 mm) w rozdzielczości 300 DPI
    background = Image.new("RGB", (page_width, page_height), "white")
    
    # Ilość kodów QR w poziomie i pionie
    cols = (page_width - margin) // (qr_size + margin)
    rows = (page_height - margin) // (qr_size + margin)
    max_codes = cols * rows
    
    # Przycięcie liczby kodów QR do maksymalnej liczby na jednej stronie. W naszym przypadku nie było to potrzebne, bo połowa strony się tymi kodami zapełniła.
    data_list = data_list[:max_codes]
    
    # Rysowanie kodów QR na stronie
    x_offset, y_offset = margin, margin
    draw = ImageDraw.Draw(background)
    
    for i, data in enumerate(data_list):
        # Generowanie kodu QR
        qr = qrcode.QRCode(box_size=10, border=1)
        qr.add_data(data)
        qr.make(fit=True)
        qr_img = qr.make_image(fill_color="black", back_color="white")
        qr_img = qr_img.resize((qr_size, qr_size), Image.Resampling.LANCZOS)
        
        # Umieszczenie kodu QR na stronie
        background.paste(qr_img, (x_offset, y_offset))
        
        # Aktualizacja pozycji
        x_offset += qr_size + margin
        if x_offset + qr_size + margin > page_width:  # Nowa linia, jeśli w następnej iteracji lewy górny róg będzie poza szerokością kartki
            x_offset = margin
            y_offset += qr_size + margin
        
        # Zatrzymanie, jeśli brak miejsca na stronie
        if y_offset + qr_size + margin > page_height:
            break
    
    # Zapisanie do pliku PDF
    background.save(file_name, "PDF")
    print(f"Plik PDF zapisany jako {file_name}") #nie chciało mi się bawić w ścieżki, bo jest to funkcja jednorazowego użytku przeze mnie, równie dobrze mogę ten plik znaleźć.

#generowanie strony do wydruku
data = [(link_do_ankiety + idpytania + "=" + hasła[i])  for i in range(1, min(liczba_kodów,20)+1)]  # Lista danych do kodów QR
generate_qr_sheet(data)  

#qr_art_my_beloved
bg_color = (94, 119, 85)
dots_color = (255,215,0)



generate_qr_with_center_image(position_x_of_qr= pozycja_x_kodu_qr,
                            position_y_of_qr= pozycja_y_kodu_qr,
                            position_x_of_code= pozycja_x_kodu_tekstowego,
                            position_y_of_code=pozycja_y_kodu_tekstowego,
                            image_bool= czy_dajemy_obrazek,
                            image_scale_divider= odwrotnie_proporcjonalna_skala_zdjęcia)
#
#generate_qr_with_center_image(position_x_of_qr= 860, position_y_of_qr= 1230,position_x_of_code= pozycja_x_kodu_tekstowego, position_y_of_code=pozycja_y_kodu_tekstowego, image_bool= 0,qr_dots_color = dots_color,qr_bg_color= bg_color)

