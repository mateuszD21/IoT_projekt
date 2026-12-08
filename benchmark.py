import statistics as st, time
import client

N = 200

def measure(fn):
    fn()
    t = []
    for _ in range(N):
        s = time.perf_counter(); r = fn(); t.append((time.perf_counter() - s) * 1000)
        assert r.status_code == 200
    return st.mean(t), st.median(t), max(t)

token = client.jwt_login().json()["token"]
import config
tests = [
    ("Hasło",            client.password_auth,           len(config.PASSWORD)),
    ("Klucz API",        client.apikey_auth,             len(config.API_KEY)),
    ("JWT – logowanie",  client.jwt_login,               len(config.PASSWORD)),
    ("JWT – żądanie z tokenem", lambda: client.jwt_data(token), len(token)),
    ("Certyfikat (mTLS)", client.cert_auth,              len(open("certs/client.crt").read())),
]
print(f"Wyniki dla {N} żądań na metodę (ms):\n")
print("| Metoda | średnia | mediana | max | rozmiar danych uwierzyt. |")
print("|---|---|---|---|---|")
for name, fn, size in tests:
    if name.startswith("JWT – żądanie"):
        token = client.jwt_login().json()["token"]
    m, med, mx = measure(fn)
    print(f"| {name} | {m:.1f} | {med:.1f} | {mx:.1f} | {size} |")
