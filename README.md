# Porównanie metod uwierzytelniania w systemach IoT

Symulator serwer–klient (Python, Flask, OpenSSL) dla czterech metod: hasła, klucze API, JWT, certyfikaty (mTLS).

## Uruchomienie
```bash
pip install -r requirements.txt
bash generate_certs.sh        # CA, certyfikat serwera, klienta i fałszywy (OpenSSL)
python server.py              # terminal 1 (HTTPS, port 5000)
python attacks.py             # terminal 2: brute force + fałszywe tokeny/certyfikaty
python benchmark.py           # terminal 2: pomiary wydajności (200 żądań na metodę)
```

## Pliki
- `server.py` – serwer Flask: `/password`, `/apikey`, `/jwt/login`, `/jwt/data`, `/cert`
- `client.py` – symulowany czujnik (po jednej funkcji na metodę)
- `attacks.py` – plik do symulowanych ataków, brute force (hasło, klucz API), fałszywy klucz/JWT/certyfikat
- `benchmark.py` – czasy żądań i rozmiar danych uwierzytelniających
