"""Tạo DB GIẢ có cấu trúc giống CVEfixes để kiểm thử pipeline.
KHÔNG phải dữ liệu thật, không dùng để báo cáo số liệu."""
import random
import sqlite3

VULN = [
    ("find_user", 'def find_user(cur, name):\n    q = "SELECT * FROM users WHERE name = \'" + name + "\'"\n    cur.execute(q)\n    return cur.fetchall()\n', "CWE-89"),
    ("run_cmd", 'def run_cmd(host):\n    import os\n    os.system("ping -c 1 " + host)\n    return True\n', "CWE-78"),
    ("load_obj", 'def load_obj(data):\n    import pickle\n    obj = pickle.loads(data)\n    return obj\n', "CWE-502"),
    ("calc", 'def calc(expr):\n    result = eval(expr)\n    return result\n', "CWE-95"),
]
FIXED = [
    'def find_user(cur, name):\n    q = "SELECT * FROM users WHERE name = ?"\n    cur.execute(q, (name,))\n    return cur.fetchall()\n',
    'def run_cmd(host):\n    import subprocess\n    subprocess.run(["ping", "-c", "1", host], check=True)\n    return True\n',
    'def load_obj(data):\n    import json\n    obj = json.loads(data)\n    return obj\n',
    'def calc(expr):\n    import ast\n    result = ast.literal_eval(expr)\n    return result\n',
]


def make(path, n_projects=40, seed=1):
    random.seed(seed)
    con = sqlite3.connect(path)
    con.executescript("""
    CREATE TABLE fixes(cve_id TEXT, hash TEXT, repo_url TEXT);
    CREATE TABLE commits(hash TEXT, repo_url TEXT, author_date TEXT);
    CREATE TABLE file_change(file_change_id TEXT, hash TEXT, programming_language TEXT);
    CREATE TABLE method_change(method_change_id TEXT, file_change_id TEXT, name TEXT,
                               code TEXT, before_change TEXT);
    CREATE TABLE cwe_classification(cve_id TEXT, cwe_id TEXT);
    """)
    mid = 0
    for p in range(n_projects):
        repo = f"https://github.com/org/proj{p}"
        for k in range(random.randint(1, 3)):
            h = f"h{p}_{k}"; cve = f"CVE-2020-{p:03d}{k}"; fid = f"f{p}_{k}"
            i = random.randrange(len(VULN))
            name, bad, cwe = VULN[i]
            # thêm hậu tố để mỗi dự án có code hơi khác nhau
            bad = bad.replace("def ", f"def p{p}_{k}_", 1) if random.random() < .85 else bad
            good = FIXED[i].replace("def ", f"def p{p}_{k}_", 1) if "p%d_%d_" % (p, k) in bad else FIXED[i]
            con.execute("INSERT INTO fixes VALUES (?,?,?)", (cve, h, repo))
            con.execute("INSERT INTO commits VALUES (?,?,?)", (h, repo, f"2020-0{1 + p % 9}-15"))
            con.execute("INSERT INTO file_change VALUES (?,?,?)", (fid, h, "Python"))
            con.execute("INSERT INTO cwe_classification VALUES (?,?)", (cve, cwe))
            for code, before in ((bad, "True"), (good, "False")):
                mid += 1
                con.execute("INSERT INTO method_change VALUES (?,?,?,?,?)",
                            (f"m{mid}", fid, name, code, before))
            # hàm rỗng/quá ngắn để kiểm tra bộ lọc
            mid += 1
            con.execute("INSERT INTO method_change VALUES (?,?,?,?,?)",
                        (f"m{mid}", fid, "tiny", "def f(): pass", "False"))
    # một file Java không được lẫn vào
    con.execute("INSERT INTO file_change VALUES ('fj','hj','Java')")
    con.execute("INSERT INTO method_change VALUES ('mj','fj','x','void x(){\n}\n}\n','True')")
    con.commit(); con.close()


if __name__ == "__main__":
    import sys
    make(sys.argv[1] if len(sys.argv) > 1 else "/tmp/fake_cvefixes.db")
