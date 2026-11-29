import os
import socket
import sys
import threading
import webbrowser
from pathlib import Path
from urllib.request import urlopen

root = Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0, str(root))
os.environ["EWS_DATABASE_URL"] = "sqlite:///" + str(Path(os.environ["LOCALAPPDATA"]) / "AcademicEWSData" / "ews.db")
import time
import shutil

database = Path(os.environ["LOCALAPPDATA"]) / "AcademicEWSData" / "ews.db"
database.parent.mkdir(exist_ok=True)
if not database.exists():
    from tempfile import NamedTemporaryFile
    with NamedTemporaryFile(dir=database.parent, delete=False) as tmp:
        with (root / "database" / "ews.db").open("rb") as source:
            shutil.copyfileobj(source, tmp)
    import getpass
    import sqlite3
    from app.security import hash_password
    try:
        with sqlite3.connect(tmp.name) as db:
            for name in ("garallah", "ali"):
                while True:
                    password = getpass.getpass(f"Choose the local password for {name}: ")
                    if password and len(password) <= 128 and password == getpass.getpass("Confirm password: "):
                        break
                    print("Passwords must match and contain 1 to 128 characters.")
                db.execute("UPDATE users SET password_hash=? WHERE username=?", (hash_password(password), name))
        db.close()
    except BaseException:
        os.unlink(tmp.name)
        raise
    try:
        os.rename(tmp.name, database)
    except FileExistsError:
        os.unlink(tmp.name)

import uvicorn
sock = socket.socket()
sock.bind(("127.0.0.1", 0))
url = "http://127.0.0.1:" + str(sock.getsockname()[1])
def open_when_ready():
    for _ in range(180):
        try:
            with urlopen(url, timeout=1) as response:
                if response.status == 200:
                    webbrowser.open(url)
                    return
        except OSError:
            time.sleep(.5)

if __name__ == "__main__":
    threading.Thread(target=open_when_ready, daemon=True).start()
    uvicorn.Server(uvicorn.Config("app.main:app", host="127.0.0.1")).run(sockets=[sock])
