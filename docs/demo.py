"""B6-1 공개 시연 도구: 제출 SQL을 임시 SQLite에서 실행하고 결과를 검증한다."""

import re
import sqlite3
import sys
from pathlib import Path
from contextlib import closing

ROOT = Path(__file__).resolve().parent.parent
TABLES = ("members", "categories", "transactions", "budgets")
QUERY_IDS = tuple(f"q{i:02d}" for i in range(1, 16))


# 기존 SQL 파일을 변경하지 않고 메모리 데이터베이스를 준비한다.
def open_demo_db():
    db = sqlite3.connect(":memory:")
    for filename in ("schema.sql", "data.sql"):
        db.executescript((ROOT / filename).read_text(encoding="utf-8-sig"))
    return db


# 원본 queries.sql에서 Q01~Q15를 순서와 설명까지 읽는다.
def load_queries():
    source = (ROOT / "queries.sql").read_text(encoding="utf-8-sig")
    parts = re.split(r"(?m)^-- (Q\d{2}\. .+)$", source)
    queries = [(title[:3].lower(), title, sql.strip()) for title, sql in zip(parts[1::2], parts[2::2])]
    if [item[0] for item in queries] != list(QUERY_IDS):
        raise ValueError("queries.sql에 Q01~Q15가 정확한 순서로 있어야 합니다.")
    return queries


# 별도 보너스 SQL 파일에서 B01~B04의 최종 SQL을 읽는다.
def load_bonus_queries():
    source = (ROOT / "docs" / "bonus_queries.sql").read_text(encoding="utf-8-sig")
    parts = re.split(r"(?m)^-- (B\d{2}\. .+)$", source)
    bonus = [(title[:3].lower(), title, sql.strip()) for title, sql in zip(parts[1::2], parts[2::2])]
    if [item[0] for item in bonus] != ["b01", "b02", "b03", "b04"]:
        raise ValueError("docs/bonus_queries.sql에 B01~B04가 모두 있어야 합니다.")
    return bonus


# 수정·삭제·인덱스는 직접 SELECT 결과 대신 변경 후 확인값을 반환한다.
def run_query(db, key, sql):
    rows = db.execute(sql).fetchall()
    if key == "q13":
        return db.execute("SELECT amount FROM transactions WHERE id=2").fetchone()
    if key == "q14":
        return db.execute("SELECT COUNT(*) FROM transactions WHERE id=10").fetchone()
    if key == "q15":
        return db.execute("PRAGMA index_list('transactions')").fetchall()
    return rows


# 원본 SQL 15개의 실행 결과와 제출된 기록을 한 줄씩 비교한다.
def verify_all():
    with closing(open_demo_db()) as db:
        expected = (ROOT / "results" / "sql-results.txt").read_text(encoding="utf-8-sig").splitlines()
        queries = load_queries()
        if len(expected) != 15:
            raise ValueError(f"결과 파일이 15줄이어야 합니다. 실제 {len(expected)}줄")
        matched = 0
        print("[CHECK] Original SQL -> isolated in-memory SQLite")
        for table in TABLES:
            print(f"[DATA] {table}: {db.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]} rows")
        for index, (key, title, sql) in enumerate(queries):
            result = run_query(db, key, sql)
            valid = f"{key.upper()}: {result}" == expected[index]
            matched += int(valid)
            print(f"{'PASS' if valid else 'FAIL'} {title}")
            if not valid:
                print(" expected:", expected[index])
                print(" actual:  ", f"{key.upper()}: {result}")
        print(f"[RESULT] {matched}/15 SQL queries match results/sql-results.txt")
        return matched == 15


# 4개 테이블, 40건, PK·FK 개수와 FK 활성화 상태를 확인한다.
def show_schema():
    with closing(open_demo_db()) as db:
        total_fks = 0
        counts = []
        for name in TABLES:
            count = db.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
            counts.append(count)
            fks = db.execute(f"PRAGMA foreign_key_list('{name}')").fetchall()
            total_fks += len(fks)
            links = ", ".join(f"{row[3]} -> {row[2]}.{row[4]}" for row in fks)
            print(f"{name}: {count} rows | PK id | FK {len(fks)} | {links or '-'}")
        enabled = db.execute("PRAGMA foreign_keys").fetchone()[0]
        violations = db.execute("PRAGMA foreign_key_check").fetchall()
        print(f"[CHECK] tables=4, FK={total_fks}, FK enabled={enabled}, violations={len(violations)}")
        return enabled == 1 and total_fks == 4 and all(count == 10 for count in counts) and not violations


# 네 제약조건에 잘못된 값을 넣어 저장이 거절되는지 확인한다.
def show_rules():
    samples = [
        ("NOT NULL", "INSERT INTO members(id,name,email) VALUES (11,NULL,'null@example.com')"),
        ("UNIQUE", "INSERT INTO members(id,name,email) VALUES (11,'중복','test01@example.com')"),
        ("CHECK", "INSERT INTO transactions(id,member_id,category_id,amount,spent_on) VALUES (11,1,1,0,'2026-11-01')"),
        ("FOREIGN KEY", "INSERT INTO transactions(id,member_id,category_id,amount,spent_on) VALUES (11,999,1,1000,'2026-11-01')"),
    ]
    with closing(open_demo_db()) as db:
        results = []
        for label, sql in samples:
            try:
                db.execute(sql)
            except sqlite3.IntegrityError as exc:
                print(f"PASS {label}: {exc}")
                results.append(True)
            else:
                print(f"FAIL {label}: invalid row was accepted")
                results.append(False)
            db.rollback()
        print("[NOTE] NOT NULL rejects SQL NULL; empty string ('') requires a separate CHECK rule.")
        return all(results)


# 없는 회원 번호는 차단되고, 부모 회원을 먼저 추가하면 허용되는지 확인한다.
def show_fk():
    with closing(open_demo_db()) as db:
        before = db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
        print("FK enabled:", db.execute("PRAGMA foreign_keys").fetchone()[0])
        try:
            db.execute("INSERT INTO transactions(id,member_id,category_id,amount,spent_on) VALUES(11,999,1,1000,'2026-11-01')")
        except sqlite3.IntegrityError as exc:
            print("PASS: missing member_id=999 rejected ->", exc)
        else:
            print("FAIL: missing member was accepted")
            return False
        db.rollback()
        db.execute("INSERT INTO members(id,name,email) VALUES(11,'회원11','test11@example.com')")
        db.execute("INSERT INTO transactions(id,member_id,category_id,amount,spent_on) VALUES(11,11,1,1000,'2026-11-01')")
        after = db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
        print(f"PASS: add parent 11 first, then child 11 | transactions {before} -> {after}")
        return after == before + 1


# FK 검사를 끄면 잘못된 참조가 들어가는 위험을 임시 DB에서만 보여준다.
def show_fk_off():
    with closing(open_demo_db()) as db:
        db.commit()
        db.execute("PRAGMA foreign_keys = OFF")
        enabled = db.execute("PRAGMA foreign_keys").fetchone()[0]
        db.execute("INSERT INTO transactions(id,member_id,category_id,amount,spent_on) VALUES(11,999,1,1000,'2026-11-01')")
        violations = db.execute("PRAGMA foreign_key_check").fetchall()
        print(f"[DEMO] foreign_keys={enabled}, invalid member_id=999 accepted in memory")
        print(f"[CHECK] foreign_key_check found {len(violations)} violation(s)")
        print("[NOTE] Demonstration only. Normal B6-1 enables FK checks.")
        return enabled == 0 and len(violations) == 1


# INNER JOIN 10행과 LEFT JOIN 13행의 차이를 데이터로 보여준다.
def show_join():
    with closing(open_demo_db()) as db:
        inner = db.execute("SELECT c.name,t.id FROM categories c INNER JOIN transactions t ON t.category_id=c.id").fetchall()
        left = db.execute("SELECT c.name,t.id FROM categories c LEFT JOIN transactions t ON t.category_id=c.id").fetchall()
        missing = [name for name, transaction_id in left if transaction_id is None]
        print(f"[JOIN] INNER: {len(inner)} rows | LEFT: {len(left)} rows")
        print("[JOIN] no transactions:", ", ".join(missing))
        return len(inner) == 10 and len(left) == 13 and missing == ["통신비", "쇼핑", "의료비"]


# Q01~Q15 중 한 개를 새로운 임시 DB에서 따로 실행한다.
def show_query(key):
    with closing(open_demo_db()) as db:
        title, sql = {item[0]: (item[1], item[2]) for item in load_queries()}[key]
        print(f"[{key.upper()}] {title}")
        print("SQL:\n" + sql)
        if key == "q12":
            avg = db.execute("SELECT AVG(t.amount) FROM transactions t JOIN categories c ON t.category_id=c.id WHERE c.type='expense'").fetchone()[0]
            print("expense average:", avg)
        if key == "q13":
            print("before amount:", db.execute("SELECT amount FROM transactions WHERE id=2").fetchone()[0])
        if key == "q14":
            print("before count:", db.execute("SELECT COUNT(*) FROM transactions WHERE id=10").fetchone()[0])
        if key == "q15":
            plan = "EXPLAIN QUERY PLAN SELECT id FROM transactions WHERE member_id=1 AND spent_on >= '2026-11-01'"
            print("before plan:", db.execute(plan).fetchall())
        result = run_query(db, key, sql)
        print("SQL result:")
        for row in result if isinstance(result, list) else [result]:
            print(" ", row)
        if key == "q15":
            print("after plan:", db.execute(plan).fetchall())
        if key in ("q13", "q14"):
            print("[SAFE] Changes exist only in temporary memory; budget.db is untouched.")


# WHERE 누락 시 모든 행이 바뀌는 위험을 임시 DB에서만 보여준다.
def show_unsafe_update():
    with closing(open_demo_db()) as db:
        query_map = {name: sql for name, _, sql in load_queries()}
        db.execute(query_map["q13"])
        db.execute(query_map["q14"])
        remaining = db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
        db.execute("UPDATE transactions SET amount=1000")
        changed = db.execute("SELECT COUNT(*) FROM transactions WHERE amount=1000").fetchone()[0]
        print(f"[CAUTION] UPDATE without WHERE changed all {changed}/{remaining} remaining rows in memory")
        print("[SAFE] This was a temporary database, not budget.db")
        return remaining == 9 and changed == 9


# JOIN과 NOT EXISTS 서브쿼리가 같은 분류를 찾는지 비교한다.
def show_compare():
    with closing(open_demo_db()) as db:
        left_sql = {key: sql for key, _, sql in load_queries()}["q08"]
        subquery_sql = {key: sql for key, _, sql in load_bonus_queries()}["b01"]
        left = db.execute(left_sql).fetchall()
        subquery = db.execute(subquery_sql).fetchall()
        print("LEFT JOIN:", left)
        print("NOT EXISTS:", subquery)
        print("PASS: same 3 categories" if left == subquery else "FAIL: different results")
        return left == subquery


# 별도 SQL 파일에 정리된 공식 보너스 지표 세 개를 실행한다.
def show_report():
    with closing(open_demo_db()) as db:
        for key, title, sql in load_bonus_queries()[1:]:
            print(f"[{key.upper()}] {title}")
            print("SQL:\n" + sql)
            for row in db.execute(sql).fetchall():
                print(" ", row)
        print("[NOTE] Bonus SQL lives in docs/bonus_queries.sql, not original queries.sql")


# 명령어에 따라 공개 시연을 실행하고 성공/실패 종료코드를 반환한다.
def main():
    if len(sys.argv) > 2:
        print("ERROR: Use one option at a time. Example: py docs/demo.py q08")
        return 2
    option = sys.argv[1].lower() if len(sys.argv) == 2 else "all"
    actions = {
        "all": verify_all, "schema": show_schema, "rules": show_rules,
        "fk": show_fk, "fkoff": show_fk_off, "join": show_join,
        "unsafe": show_unsafe_update, "compare": show_compare, "report": show_report,
    }
    if option in actions:
        return 0 if actions[option]() is not False else 1
    if option in QUERY_IDS:
        show_query(option)
        return 0
    print("Usage: py docs/demo.py [all|schema|rules|fk|fkoff|join|q01..q15|unsafe|compare|report]")
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, sqlite3.Error, ValueError, KeyError) as exc:
        print(f"ERROR: {exc} | Run this in the B6-1 folder containing schema.sql.")
        sys.exit(1)
