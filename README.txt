BOMB DDOS v2.5 — Wi-Fi Router Lab + INTERNET MESSENGER
=====================================================

ZACHOWANE FUNKCJE
- wykrywanie lokalnej bramy IPv4
- pojedynczy ping co 1/2/5 sekund, opóźnienie, utrata pakietów, wykres
- eksport raportu CSV
- brak floodingu, DDoS i botów sieciowych

INTERNET MESSENGER
- aplikacja tworzy tymczasowy pokój i link dla odbiorcy
- odbiorca otwiera link w zwykłej przeglądarce; niczego nie instaluje
- nadawca wysyła wiadomości z aplikacji
- pokoje i wiadomości są przechowywane w pamięci serwera maksymalnie godzinę
- wiadomości do 500 znaków; maksymalnie 100 ostatnich wiadomości na pokój

WAŻNE: SERWER POŚREDNICZĄCY
Sama aplikacja nie może wysłać wiadomości na dowolny publiczny adres IP. Obie strony łączą się z serwerem pośredniczącym. Nie wpisuj IP kolegi — wyślij mu link do pokoju.

URUCHOMIENIE SERWERA TESTOWEGO (TYLKO NA SWOIM KOMPUTERZE)
1. Zainstaluj Python 3.10+.
2. Otwórz CMD w folderze relay.
3. Wpisz: py server.py
4. Serwer testowy będzie dostępny pod http://127.0.0.1:8080.
5. W aplikacji domyślnie ustawiony jest adres http://127.0.0.1:8080. Kliknij „UTWÓRZ POKÓJ + LINK DLA KOLEGI”.

Aby kolega z innej sieci mógł otworzyć link, relay musi być wdrożony na publicznym hostingu z HTTPS. Lokalny adres 127.0.0.1 działa tylko na komputerze, na którym uruchomiono serwer. Nie wystawiaj serwera testowego bezpośrednio do internetu. Wdrożenie produkcyjne powinno używać HTTPS, limitów żądań i trwałego/odpowiednio zabezpieczonego hostingu.

BUDOWANIE EXE
1. Otwórz CMD w głównym folderze projektu.
2. Uruchom build_exe.bat.
3. EXE będzie w dist\BOMB-DDOS.exe.

Projekt przeznaczony dla Windows 10/11. Testy sieciowe wykonuj tylko na urządzeniach i sieciach, do których masz uprawnienia.


WDROZENIE PUBLICZNE NA RENDER (v2.5.3)
======================================
1. Utworz repozytorium na GitHubie i wgraj zawartosc folderu BOMB-DDOS-WIFI.
2. Zaloguj sie na render.com przez GitHub.
3. Wybierz New + -> Blueprint i wskaz repozytorium.
4. Render odczyta render.yaml i utworzy usluge bomb-ddos-messenger-relay.
5. Po wdrozeniu skopiuj adres HTTPS uslugi, np. https://twoja-usluga.onrender.com.
6. Uruchom BOMB DDOS, otworz INTERNET MESSENGER i w polu ADRES SERWERA wpisz ten adres HTTPS (bez koncowego /).
7. Kliknij UTWORZ POKOJ + LINK DLA KOLEGI, skopiuj link i wyslij koledze.
8. Kolega otwiera link w przegladarce i zostawia strone otwarta.

UWAGA: darmowy hosting moze usypiac usluge po okresie bezczynnosci, wiec pierwsze polaczenie po przerwie moze chwile potrwac. Pokoje sa przechowywane w pamieci procesu i wygasaja po godzinie; restart/usypianie serwera moze je skasowac. Nie uzywaj do poufnych danych.
