"""Exercise the installed API against a disposable SQLite backup. No live writes."""
import csv
import io
import os
import secrets
import sqlite3
import sys
import tempfile
from contextlib import closing
from pathlib import Path

def audit(source, destination):
    with closing(sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)) as live:
        with closing(sqlite3.connect(destination)) as copy:
            live.backup(copy)
    os.environ["EWS_DATABASE_URL"] = "sqlite:///" + destination.as_posix()
    from app.db.database import engine
    from app.main import app
    from app.ml.features import FEATURE_ORDER
    from app.security import hash_password
    from fastapi.testclient import TestClient

    password = secrets.token_urlsafe(32)
    sid = "000" + str(secrets.randbelow(10**12)).zfill(12)
    with closing(sqlite3.connect(destination)) as db:
        db.row_factory = sqlite3.Row
        assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
        count = db.execute("SELECT COUNT(*), COUNT(DISTINCT student_id) FROM students").fetchone()
        assert count[0] == count[1]
        print("PASS integrity, relations and distinct IDs:", count[0])
        # Only the disposable copy receives a test user.
        uname = "audit-" + secrets.token_hex(6)
        db.execute("INSERT INTO users(username,email,full_name,password_hash,role,is_active,created_at,updated_at) VALUES (?,?,?,?,'admin',1,CURRENT_TIMESTAMP,CURRENT_TIMESTAMP)",(uname,uname+"@example.org","Audit",hash_password(password)))
        db.commit()
        sample = db.execute("SELECT * FROM students LIMIT 1").fetchone()
        assert sample is not None, "This audit requires one existing student as fixture"
        item = {k:sample[k] for k in FEATURE_ORDER}
        item.update(student_id=sid,full_name="سجل اختبار مؤقت",gpa=2.25,attendance_rate=84)
        with TestClient(app) as client:
            url = "/api/students/" + sid
            assert client.get(url).status_code in (401,403)
            response = client.post("/api/auth/login",json={"identifier":uname,"password":password})
            response.raise_for_status()
            client.headers["Authorization"] = "Bearer " + response.json()["access_token"]
            response = client.post("/api/students",json=item)
            assert response.status_code == 201, response.status_code
            assert client.post("/api/students",json=item).status_code == 409
            assert client.put(url,json={"attendance_rate":101}).status_code == 422
            record = client.get(url).json()
            assert all(record[k] == v for k,v in item.items())
            persisted = db.execute("SELECT * FROM students WHERE student_id=?",(sid,)).fetchone()
            assert all(persisted[k] == v for k,v in item.items())
            assert client.get("/api/students",params={"search":sid}).json()["total"] == 1
            print("PASS authenticated create, durable field values, search, duplicate and invalid input")
            pred = client.post("/api/predict/student/"+sid+"?explain=false")
            pred.raise_for_status()
            result = pred.json()["prediction"]
            stored = db.execute("SELECT last_probability,last_risk_level FROM students WHERE student_id=?",(sid,)).fetchone()
            assert tuple(stored) == (result["probability"],result["risk_level"])
            assert 0 <= result["probability"] <= 1
            assert client.put(url,json={"full_name":"طالب اختبار"}).json()["last_risk_level"] == result["risk_level"]
            assert client.put(url,json={"gpa":3.75}).json()["last_risk_level"] is None
            assert client.get(url+"/history").json()["predictions"][0]["probability"] == result["probability"]
            print("PASS prediction output, stored history and invalidation after academic edit")
            data=io.StringIO()
            writer=csv.DictWriter(data,fieldnames=["student_id"]+FEATURE_ORDER,extrasaction="ignore")
            writer.writeheader()
            writer.writerow(item)
            response=client.post("/api/batch/analyze",files={"file":("input.csv",data.getvalue().encode("utf-8-sig"),"text/csv")})
            response.raise_for_status()
            batch=response.json()
            assert batch["results"][0]["student_id"] == sid
            assert client.get(url).json()["last_probability"] is None
            output=client.get("/api/batch/"+batch["batch_id"]+"/export")
            output.raise_for_status()
            row=next(csv.DictReader(io.StringIO(output.content.decode("utf-8-sig"))))
            assert row["student_id"] == sid and float(row["probability"]) == batch["results"][0]["probability"]
            print("PASS CSV upload, leading zeroes, batch export and isolation of alternate inputs")
            response=client.get("/api/reports/students/export")
            response.raise_for_status()
            rows=list(csv.DictReader(io.StringIO(response.content.decode("utf-8-sig"))))
            saved={r["student_id"]:r for r in db.execute("SELECT * FROM students")}
            assert len(rows) == len(saved) == count[0]+1
            assert {r["student_id"] for r in rows} == set(saved)
            for row in rows:
                current=saved[row["student_id"]]
                for k in ["student_id","full_name",*FEATURE_ORDER,"probability","risk_level"]:
                    field={"probability":"last_probability","risk_level":"last_risk_level"}.get(k,k)
                    val=current[field]
                    if isinstance(val,(int,float)):
                        assert float(row[k]) == val
                    else:
                        assert row[k] == (val or "")
            summary=client.get("/api/dashboard/summary").json()
            assert summary["total_students"] == len(rows)
            for level in ("low","medium","high"):
                assert summary[level] == sum(r["risk_level"]==level for r in rows)
            assert summary["not_evaluated"] == sum(not r["risk_level"] for r in rows)
            print("PASS full CSV export and dashboard totals reconciled to SQLite:",len(rows))
            assert client.delete(url).status_code == 200
            assert client.get(url).status_code == 404
            assert db.execute("SELECT COUNT(*) FROM students").fetchone()[0] == count[0]
            assert not db.execute("PRAGMA foreign_key_check").fetchall()
            assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
            print("PASS deletion and final integrity")
    engine.dispose()

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        audit(Path(sys.argv[1]),Path(tmp)/"audit.db")
