import hashlib, hmac, os, ssl, time
import jwt
from flask import Flask, request, jsonify
import config

app = Flask(__name__)

# hasła: w bazie tylko skrót scrypt + sól
SALT = os.urandom(16)
def hash_pw(pw): return hashlib.scrypt(pw.encode(), salt=SALT, n=2**14, r=8, p=1)
DB_PASSWORDS = {config.USER: hash_pw(config.PASSWORD)}

# klucze API: w bazie tylko skrót SHA-256
DB_API_KEYS = {hashlib.sha256(config.API_KEY.encode()).hexdigest(): config.USER}

def deny(): return jsonify(error="unauthorized"), 401

def check_password(user, pw):
    stored = DB_PASSWORDS.get(user)
    return stored is not None and hmac.compare_digest(stored, hash_pw(pw))

@app.post("/password")
def password():
    d = request.get_json(silent=True) or {}
    if check_password(d.get("user", ""), d.get("password", "")):
        return jsonify(data="temperatura=21.5", user=d["user"])
    return deny()

@app.get("/apikey")
def apikey():
    h = hashlib.sha256(request.headers.get("X-API-Key", "").encode()).hexdigest()
    user = DB_API_KEYS.get(h)
    return jsonify(data="temperatura=21.5", user=user) if user else deny()

@app.post("/jwt/login")
def jwt_login():
    d = request.get_json(silent=True) or {}
    if not check_password(d.get("user", ""), d.get("password", "")):
        return deny()
    now = int(time.time())
    token = jwt.encode({"sub": d["user"], "iat": now, "exp": now + config.JWT_TTL},
                       config.JWT_SECRET, algorithm="HS256")
    return jsonify(token=token)

@app.get("/jwt/data")
def jwt_data():
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return deny()
    try:
        claims = jwt.decode(auth[7:], config.JWT_SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        return deny()
    return jsonify(data="temperatura=21.5", user=claims["sub"])

@app.get("/cert")
def cert():
    sock = request.environ.get("werkzeug.socket")
    peer = sock.getpeercert() if sock is not None else None
    if not peer:
        return deny()
    cn = dict(x[0] for x in peer["subject"])["commonName"]
    return jsonify(data="temperatura=21.5", user=cn)

if __name__ == "__main__":
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain("certs/server.crt", "certs/server.key")
    ctx.load_verify_locations(config.CA)
    ctx.verify_mode = ssl.CERT_OPTIONAL   # cert klienta wymagany tylko dla /cert
    app.run(host=config.HOST, port=config.PORT, ssl_context=ctx, threaded=True)
