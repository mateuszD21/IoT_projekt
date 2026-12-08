import base64, json, time
import jwt, requests
import client, config

def ok(call):
    try:
        return call().status_code == 200
    except requests.exceptions.SSLError:
        return False

WORDLIST = ["123456", "password", "admin", "12345678", "letmein", "111111", "abc123",
            "iloveyou", "monkey", "dragon", "12345", "test", "root", "sensor1", "welcome",
            "qwerty", "zaq12wsx", "haslo123"]   # "12345" jest hasłem czujnika

def brute_force_password():
    t = time.perf_counter()
    for i, w in enumerate(WORDLIST, 1):
        if ok(lambda: client.password_auth(pw=w)):
            return f"ZŁAMANE: hasło '{w}' po {i} próbach, {time.perf_counter()-t:.1f} s"
    return "nie złamano"

def brute_force_apikey(n=300):
    t = time.perf_counter()
    for i in range(n):
        if ok(lambda: client.apikey_auth(key=f"{i:032x}")):
            return f"ZŁAMANE po {i+1} próbach"
    return f"nie złamano ({n} prób, {time.perf_counter()-t:.1f} s; przestrzeń 2^128)"

def b64(d): return base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b"=").decode()

def fake_jwt():
    now = int(time.time())
    claims = {"sub": "sensor1", "iat": now, "exp": now + 600}
    wrong_secret = jwt.encode(claims, "zly-sekret", algorithm="HS256")
    alg_none = f"{b64({'alg': 'none', 'typ': 'JWT'})}.{b64(claims)}."
    tampered = client.jwt_login().json()["token"].split(".")
    tampered[1] = b64({**claims, "sub": "admin"})
    return {"podpis zły sekretem": ok(lambda: client.jwt_data(wrong_secret)),
            "alg=none": ok(lambda: client.jwt_data(alg_none)),
            "zmieniony payload": ok(lambda: client.jwt_data(".".join(tampered)))}

def jwt_expiry(wait=15):
    token = client.jwt_login().json()["token"]
    now = ok(lambda: client.jwt_data(token))
    print(f" Przerwa {wait} s na wygaśnięcie tokenu...")
    time.sleep(wait)
    later = ok(lambda: client.jwt_data(token))
    return now, later

def fake_cert():
    return ok(lambda: client.cert_auth("certs/fake.crt", "certs/fake.key"))

def fake_apikey():
    return ok(lambda: client.apikey_auth("0" * 32))

if __name__ == "__main__":
    try:
        good = client.password_auth().status_code == 200 and client.apikey_auth().status_code == 200 \
            and client.cert_auth().status_code == 200
    except Exception as e:
        good = False; print("Błąd połączenia:", e)
    if not good:
        raise SystemExit("Poprawne dane nie działają - sprawdź serwer i certyfikaty (certs/).")
    print("Brute force ")
    print("Hasło  :", brute_force_password())
    print("Klucz API:", brute_force_apikey())
    print("Fałszywe dane")
    print("Fałszywy klucz API :", fake_apikey())
    for k, v in fake_jwt().items():
        print(f"Fałszywy JWT ({k}):", v)
    print("Fałszywy certyfikat (samopodpisany):", fake_cert())
    print("Ważność tokenu JWT")
    now, later = jwt_expiry(wait=15)
    print("Poprawny token od razu    :", now)
    print("Ten sam token po 15 s     :", later)
