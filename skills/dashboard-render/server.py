"""Dashboard Botrender. Jalankan: python server.py  ->  http://127.0.0.1:4780"""
import json, os, shutil, sys, threading
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = Path(os.environ.get("BOTRENDER_DB", HERE / "database.json"))
EXAMPLE = HERE / "database.example.json"
PORT = int(os.environ.get("BOTRENDER_PORT", "4780"))
HOSTS = {f"127.0.0.1:{PORT}", f"localhost:{PORT}"}
STATUS = {"antre", "jalan", "selesai", "gagal"}
LOCK = threading.Lock()


class Bad(Exception):
    pass


def load():
    if not DB.exists():
        shutil.copyfile(EXAMPLE, DB)
    return json.loads(DB.read_text(encoding="utf-8"))


def save(db):
    shutil.copyfile(DB, DB.with_suffix(".backup.json"))
    tmp = DB.with_suffix(".tmp")
    tmp.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, DB)


def now():
    return datetime.now().isoformat(timespec="seconds")


def text(body, key, limit=500):
    v = body.get(key, "")
    if not isinstance(v, str):
        raise Bad(f"{key} harus berupa teks")
    return v.strip()[:limit]


def find(rows, id_, label):
    for r in rows:
        if r["id"] == id_:
            return r
    raise Bad(f"{label} tidak ditemukan")


def update_team(db, b):
    t = find(db["tim"], b.get("id"), "Tim")
    email, pid = text(b, "email").lower(), text(b, "profileId")
    if pid and pid not in {p["id"] for p in db["profil_ego"]}:
        raise Bad("Profil Ego tidak dikenal")
    if email and "@" not in email:
        raise Bad("Email tidak valid")
    for o in db["tim"]:
        if o is t:
            continue
        if email and o["email"].lower() == email:
            raise Bad(f"Email ini sudah dipakai {o['nama']}")
        if pid and o["profileId"] == pid:
            raise Bad(f"Profil Ego ini sudah dipakai {o['nama']}")
    if (email, pid) != (t["email"], t["profileId"]) and any(
            j["tim"] == t["id"] and j["status"] == "jalan" for j in db["render"]):
        raise Bad("Akun tidak bisa diganti selama render tim ini berjalan")
    t.update(nama=text(b, "nama", 60) or t["nama"], email=email, profileId=pid)


def add_job(db, b):
    t = find(db["tim"], b.get("tim"), "Tim")
    if not (t["email"] and t["profileId"]):
        raise Bad(f"{t['nama']} belum punya akun. Isi dulu di Tim & Akun")
    title = text(b, "judul", 120)
    if not title:
        raise Bad("Judul wajib diisi")
    db["render"].append({
        "id": max((j["id"] for j in db["render"]), default=0) + 1,
        "tim": t["id"], "judul": title, "sumber": text(b, "sumber"),
        "status": "antre", "gpu": "", "hasil": "", "catatan": "",
        "email": "", "profileId": "", "dibuat": now(), "selesai": ""})


def update_job(db, b):
    j = find(db["render"], b.get("id"), "Render")
    s = b.get("status", j["status"])
    if s not in STATUS:
        raise Bad("Status tidak dikenal")
    if s == "jalan" and j["status"] != "jalan":
        t = find(db["tim"], j["tim"], "Tim")
        if not (t["email"] and t["profileId"]):
            raise Bad(f"{t['nama']} belum punya akun")
        j["email"], j["profileId"] = t["email"], t["profileId"]
    if s != j["status"]:
        j["selesai"] = now() if s in ("selesai", "gagal") else ""
    j["status"] = s
    for k in ("gpu", "hasil", "catatan"):
        if k in b:
            j[k] = text(b, k)


def delete_job(db, b):
    j = find(db["render"], b.get("id"), "Render")
    if j["status"] == "jalan":
        raise Bad("Render yang berjalan tidak bisa dihapus")
    db["render"].remove(j)


def order_gpu(db, b):
    order = b.get("urutan")
    byname = {g["nama"]: g for g in db["gpu"]}
    if not isinstance(order, list) or sorted(map(str, order)) != sorted(byname):
        raise Bad("Urutan GPU tidak valid")
    db["gpu"] = [byname[n] for n in order]


def set_profiles(db, b):
    rows = b.get("profil")
    if not isinstance(rows, list) or not rows:
        raise Bad("Daftar profil kosong")
    new = []
    for r in rows:
        if not isinstance(r, dict) or not text(r, "id") or not text(r, "nama"):
            raise Bad("Tiap profil butuh id dan nama")
        new.append({"id": text(r, "id"), "nama": text(r, "nama", 120)})
    ids = {p["id"] for p in new}
    if len(ids) != len(new):
        raise Bad("Ada id profil yang ganda")
    for t in db["tim"]:
        if t["profileId"] and t["profileId"] not in ids:
            raise Bad(f"Profil {t['nama']} tidak ada di daftar baru")
    db["profil_ego"] = new


ACTIONS = {"/api/tim": update_team, "/api/render": add_job,
           "/api/render/ubah": update_job, "/api/render/hapus": delete_job,
           "/api/gpu": order_gpu, "/api/profil": set_profiles}


class H(BaseHTTPRequestHandler):
    def send(self, code, body, ctype="application/json; charset=utf-8"):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        origin = self.headers.get("Origin")
        return self.headers.get("Host") in HOSTS and (
            origin is None or origin.removeprefix("http://") in HOSTS)

    def do_GET(self):
        if not self.allowed():
            return self.send(403, {"error": "Ditolak"})
        if self.path == "/":
            return self.send(200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
        if self.path == "/api/db":
            try:
                with LOCK:
                    db = load()
                return self.send(200, db)
            except (OSError, ValueError) as e:
                return self.send(500, {"error": f"database.json tidak bisa dibaca: {e}"})
        self.send(404, {"error": "Tidak ada"})

    def do_POST(self):
        if not self.allowed() or self.headers.get_content_type() != "application/json":
            return self.send(403, {"error": "Ditolak"})
        action = ACTIONS.get(self.path)
        if not action:
            return self.send(404, {"error": "Tidak ada"})
        try:
            size = int(self.headers.get("Content-Length", 0))
            if size > 100_000:
                raise Bad("Data terlalu besar")
            body = json.loads(self.rfile.read(size))
            if not isinstance(body, dict):
                raise Bad("Data tidak valid")
            with LOCK:
                db = load()
                action(db, body)
                save(db)
            self.send(200, db)
        except (Bad, ValueError) as e:
            self.send(400, {"error": str(e)})
        except OSError as e:
            self.send(500, {"error": f"Gagal menyimpan: {e}"})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print(f"Dashboard Botrender: http://127.0.0.1:{PORT}", flush=True)
    try:
        ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
    except KeyboardInterrupt:
        sys.exit(0)
