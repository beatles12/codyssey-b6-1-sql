# CODYSSEY B6-1 · SQL로 만드는 용돈기입장

**돈을 쓴 사람, 사용한 금액, 지출 종류, 월별 예산을 관계형 데이터베이스로 관리하는 프로젝트입니다.**

회원·분류·거래·예산 네 가지 테이블을 설계하고, 실제 샘플 40건을 넣은 뒤 SQL 15개로 필요한 정보를 조회하고 분석합니다. 기존 B2-1 용돈기입장과 같은 주제를 사용한 별도의 SQL 실습이며, B2-1 앱의 저장소를 교체하거나 데이터를 이전한 것은 아닙니다.

> 핵심 흐름: **설계 → 데이터 입력 → 조회 → 연결 → 집계 → 수정·삭제 → 검색 최적화 → 검증**

![프로젝트 전체 흐름과 제출 파일](docs/readme/00-overview.svg)

## 0. 시작하기 — DB, SQLite, SQL은 무엇이 다를까요?

DB를 여러 개의 서랍이 있는 자료 보관함으로 생각하면 쉽습니다. SQLite는 그 보관함을 관리하는 엔진이고, SQL은 엔진에게 일을 요청하는 언어입니다.

![SQL 명령을 SQLite 엔진이 처리하고 DB에서 데이터를 읽는 과정](docs/readme/05-db-sqlite-sql.svg)

| 용어 | 쉬운 뜻 | 이 프로젝트 |
| --- | --- | --- |
| DB (Database) | 실제 자료를 보관하는 곳 | 파일 DB 또는 임시 메모리 DB |
| SQLite | DB에 넣고 찾고 고치는 엔진 | Python의 sqlite3로 실행 |
| SQL | 엔진에게 무엇을 할지 알려주는 언어 | schema.sql, data.sql, queries.sql |
| Python | SQL 실행을 도와주는 프로그래밍 언어 | docs/demo.py (시연 도구) |

예를 들어 `SELECT * FROM members;`는 회원 테이블의 모든 행과 열을 보여달라는 SQL입니다. Python에서 직접 회원을 찾는 것이 아니라 SQLite가 SQL을 처리합니다.

### 실행 준비

VS Code에서 `schema.sql`과 `README.md`가 있는 프로젝트 폴더를 열고 **터미널 → 새 터미널 → PowerShell**을 선택합니다. 아래 명령은 Python이 설치되어 있고 현재 폴더가 맞는지 확인하는 용도입니다.

```powershell
Get-Location
Test-Path .\schema.sql
Test-Path .\docs\demo.py
py --version
```

`Test-Path`는 두 줄 모두 `True`이면 됩니다. `py`는 Windows Python 실행 명령입니다. 외부 패키지 설치나 웹 서버 실행은 필요하지 않습니다.

이 설명서에서는 실제 원본 SQL과 실행 결과를 바로 확인하기 위해 `docs/demo.py`를 사용합니다. 각 명령은 독립된 임시 DB를 사용하므로 기존 파일 DB와 원본 SQL이 바뀌지 않습니다.

## 1. 설계 — 왜 하나의 표를 네 개로 나눴을까요?

![한 표에 반복 저장하는 방식과 테이블을 나누는 방식 비교](docs/readme/10-excel-vs-db.svg)

회원01이 점심을 먹고 커피를 사고 버스를 탔다고 생각해 봅시다. 한 표에 모든 내용을 반복 기록하면 이름과 이메일을 매번 적게 됩니다. 이메일이 바뀌면 여러 줄을 고쳐야 하고, 한 줄만 틀려도 정보가 어긋날 수 있습니다.

관계형 DB에서는 회원 정보는 회원 테이블에 한 번만 저장하고, 거래에는 회원 번호를 적습니다. 분류도 번호로 연결합니다. 성격이 다른 정보를 분리해 중복과 불일치를 줄이는 설계가 정규화의 기본 생각입니다. 엑셀도 관계를 표현할 수 있지만, 관계형 DB의 장점은 관계를 키와 제약조건으로 선언하고 저장할 때 검사할 수 있다는 점입니다.

### 1-1. 네 개의 테이블 — 무엇을 담는가?

![회원과 분류를 부모로 두고 거래와 예산을 연결한 ERD](docs/readme/20-erd.svg)

| 테이블 | 역할 | 컬럼 | 행 수 |
| --- | --- | --- | --- |
| `members` 회원 | 누가 돈을 쓰는가? | id, name, email | 10 |
| `categories` 분류 | 어떤 종류의 수입·지출인가? | id, name, type | 10 |
| `transactions` 거래 | 언제 얼마를 썼거나 받았는가? | id, member_id, category_id, amount, spent_on, memo | 10 |
| `budgets` 예산 | 한 달에 얼마까지 사용할 것인가? | id, member_id, category_id, month, limit_amount | 10 |

ERD(Entity Relationship Diagram)는 테이블과 연결 관계를 그린 설계도입니다. 컬럼은 표의 세로 항목, 행은 한 건의 정보입니다. 예를 들어 회원 이름은 컬럼이고 회원01의 정보 전체는 한 행입니다.

### 1-2. PK와 FK — 실제 커피 거래 한 건으로 이해하기

아래는 `data.sql`에 있는 실제 데이터 일부입니다.

| members.id (PK) | name | email |
| --- | --- | --- |
| 1 | 회원01 | test01@example.com |

| categories.id (PK) | name | type |
| --- | --- | --- |
| 3 | 카페 | expense |

| transactions.id (PK) | member_id (FK) | category_id (FK) | amount | spent_on | memo |
| --- | --- | --- | --- | --- | --- |
| 2 | 1 | 3 | 5500 | 2026-11-04 | 커피 |

거래 2번 → `member_id=1` → 회원01, `category_id=3` → 카페. 이름과 분류를 거래 표에 다시 쓰지 않아도 번호를 따라가면 알 수 있습니다.

- **PK (Primary Key, 기본키)**: 각 행을 구별하는 고유 번호. 네 테이블 모두 `id INTEGER PRIMARY KEY`입니다.
- **FK (Foreign Key, 외래키)**: 다른 테이블의 행을 참조하는 번호. 거래와 예산의 `member_id`, `category_id`입니다.
- **1:N (일대다)**: 회원 한 명이 여러 거래 또는 예산을 가질 수 있습니다. 분류 한 개도 여러 거래 또는 예산에서 사용될 수 있습니다.

실제 관계 네 가지는 다음과 같습니다.

| 부모(1) | 자식(N) | 연결 컬럼 |
| --- | --- | --- |
| members | transactions | transactions.member_id → members.id |
| categories | transactions | transactions.category_id → categories.id |
| members | budgets | budgets.member_id → members.id |
| categories | budgets | budgets.category_id → categories.id |

회원01은 거래 5건과 예산 3건을 갖습니다. 반대로 거래 한 건은 반드시 회원 한 명과 분류 한 개를 참조합니다. 모든 회원이 거래를 가져야 하는 것은 아닙니다. 거래와 예산을 직접 연결하는 외래키는 없으며, 두 정보를 함께 분석할 때 회원·분류·월 조건을 맞춰 연결합니다.

### 1-3. 실제 스키마 만들기

스키마(schema)는 테이블에 어떤 항목과 규칙이 있는지 정한 설계입니다. 원본 [`schema.sql`](schema.sql)에서 `CREATE TABLE IF NOT EXISTS`로 테이블을 만듭니다. 이미 같은 이름의 테이블이 있다면 새로 생성하지 않는다는 뜻입니다.

먼저 회원 테이블을 만듭니다.

```sql
CREATE TABLE IF NOT EXISTS members (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);
```

`id`는 고유 번호, `name`은 이름, `email`은 이메일입니다. `INTEGER`는 정수, `TEXT`는 문자열이며 `NOT NULL`은 SQL NULL을 허용하지 않는 규칙입니다. `UNIQUE`는 이메일 중복을 막습니다.

그다음 수입·지출 분류를 만듭니다.

```sql
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('income', 'expense')),
    UNIQUE (name, type)
);
```

`type`은 `income`(수입), `expense`(지출)만 허용합니다. `UNIQUE (name, type)`은 이름과 유형의 조합이 중복되면 안 된다는 뜻입니다. 이름만 같은 분류라도 유형이 다르면 저장할 수 있습니다.

거래 테이블은 회원·분류에 연결됩니다.

```sql
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY,
    member_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    amount INTEGER NOT NULL CHECK (amount > 0),
    spent_on TEXT NOT NULL,
    memo TEXT,
    FOREIGN KEY (member_id) REFERENCES members(id),
    FOREIGN KEY (category_id) REFERENCES categories(id)
);
```

`REFERENCES members(id)`는 회원 테이블의 id를 참조한다는 뜻입니다. 금액은 수입도 지출도 양수로 저장하고 분류의 `type`으로 구별합니다. 거래일은 `YYYY-MM-DD` 형식의 문자열로 통일해 날짜 비교와 정렬에 사용합니다. `memo`는 NULL을 허용합니다.

예산은 실제 거래와 따로 기록합니다.

```sql
CREATE TABLE IF NOT EXISTS budgets (
    id INTEGER PRIMARY KEY,
    member_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    month TEXT NOT NULL,
    limit_amount INTEGER NOT NULL CHECK (limit_amount >= 0),
    FOREIGN KEY (member_id) REFERENCES members(id),
    FOREIGN KEY (category_id) REFERENCES categories(id),
    UNIQUE (member_id, category_id, month)
);
```

`month`는 `YYYY-MM`, `limit_amount`는 예산 한도입니다. 한 회원이 같은 분류에 같은 달의 예산을 두 번 등록하지 못하도록 세 컬럼 조합에 UNIQUE를 적용했습니다. 거래 금액은 0보다 커야 하지만 예산 한도는 0도 허용합니다.

SQLite는 일반 테이블에서 타입을 유연하게 처리합니다. 현재 `TEXT NOT NULL`만으로 날짜 형식이나 빈 문자열까지 엄격히 검사하지는 않습니다. 이것은 현재 구현의 한계입니다.

## 2. 데이터 무결성 — 잘못된 정보는 들어오지 못하게

무결성이란 정보가 정해진 규칙과 관계를 지키는 상태입니다. 잘못 저장한 뒤 수정하기보다 처음부터 저장을 막습니다.

![NOT NULL UNIQUE CHECK FOREIGN KEY가 잘못된 입력을 차단하는 구조](docs/readme/30-rules.svg)

| 규칙 | 실제 선언 | 실패 사례 |
| --- | --- | --- |
| NOT NULL | name TEXT NOT NULL | 회원 이름에 SQL NULL 입력 |
| UNIQUE | email TEXT NOT NULL UNIQUE | 기존 이메일 중복 |
| CHECK | CHECK (amount > 0) | 거래 금액 0원 또는 음수 |
| FOREIGN KEY | REFERENCES members(id) | 없는 회원 999번을 거래에서 참조 |

`NULL`은 값 자체가 없다는 뜻이고 `''`는 길이 0인 문자열입니다. 현재 NOT NULL은 NULL만 차단합니다. 빈 문자열까지 막으려면 별도의 CHECK 규칙을 추가해야 합니다.

SQLite는 외래키 검사를 연결마다 활성화해야 하므로 원본 SQL의 처음에 `PRAGMA foreign_keys = ON;`을 실행합니다. PRAGMA는 SQLite 설정이나 정보를 다루는 SQLite 전용 명령입니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py rules
```

```text
PASS NOT NULL: NOT NULL constraint failed: members.name
PASS UNIQUE: UNIQUE constraint failed: members.email
PASS CHECK: CHECK constraint failed: amount > 0
PASS FOREIGN KEY: FOREIGN KEY constraint failed
```

여기서 오류 문구는 일부러 넣은 잘못된 데이터를 거절했다는 뜻입니다. PASS는 검사가 예상대로 작동했음을 의미합니다.

### 외래키가 실제로 작동하는 이유

**직접 실행 — PowerShell**

```powershell
py docs/demo.py fk
```

없는 회원 999번의 거래는 거절됩니다. 회원 11번을 먼저 추가하고 회원 11번을 참조하는 거래를 넣으면 거래가 10건에서 11건이 됩니다.

추가로 아래 명령은 외래키 검사를 일부러 끄고 잘못된 참조가 저장되는 위험을 보여줍니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py fkoff
```

`foreign_keys=0`이면 잘못된 회원 번호가 들어가고 `foreign_key_check`에서 위반 1건이 확인됩니다. 이 실험은 임시 DB에서만 이루어지며 정상 실행에서는 항상 FK 검사를 켭니다.

## 3. 데이터 입력 — 부모를 먼저, 자식을 나중에

![데이터 입력 순서](docs/readme/40-order.svg)

테이블을 만든 뒤 [`data.sql`](data.sql)의 `INSERT INTO`로 데이터를 넣습니다. 참조 대상이 되는 부모가 먼저 존재해야 하므로 회원·분류부터 넣고 거래·예산을 넣습니다.

아래는 원본의 일부입니다. 거래는 회원 1번과 분류 1번을 참조합니다.

```sql
-- 회원 1번과 식비 분류 1번이 존재한 다음 거래를 넣는다.
INSERT INTO transactions
(id, member_id, category_id, amount, spent_on, memo) VALUES
(1, 1, 1, 12000, '2026-11-03', '점심');
```

`INSERT INTO` 뒤에는 테이블 이름, 괄호에는 컬럼 이름, `VALUES` 뒤에는 같은 순서의 실제 값을 적습니다. 이미 같은 PK가 있는 DB에 다시 넣으면 중복 오류가 날 수 있습니다. 시연은 항상 새 DB에서 실행하므로 그런 문제가 없습니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py schema
```

```text
members: 10 rows | PK id | FK 0 | -
categories: 10 rows | PK id | FK 0 | -
transactions: 10 rows | PK id | FK 2 | ...
budgets: 10 rows | PK id | FK 2 | ...
[CHECK] tables=4, FK=4, FK enabled=1, violations=0
```

`FK enabled=1`은 검사 활성화, `violations=0`은 관계를 위반한 데이터가 없다는 뜻입니다. 네 테이블에 10건씩 총 40건이 들어갔습니다.

---

## 4. 기본 조회 — Q01~Q04

SQL에서 가장 먼저 익힐 명령은 SELECT입니다. `FROM`에서 자료를 가져오고, `WHERE`로 조건에 맞는 행을 골라, `ORDER BY`로 정렬하고, `LIMIT`으로 개수를 제한합니다. `SELECT` 뒤에는 화면에 표시할 컬럼을 적습니다.

실행 결과를 이해하기 위한 개념적 순서는 `FROM → WHERE → SELECT → ORDER BY → LIMIT`입니다. 실제 SQLite 내부 실행 계획과는 구분합니다.

![최근 거래 다섯 건을 선택하는 정렬과 LIMIT 과정](docs/readme/50-select-flow.svg)

### Q01 | 최근 거래 5건 찾기

**하고 싶은 일:** 최근 거래 5건 조회.

실제 SQL — [`queries.sql`](queries.sql)

```sql
SELECT id, member_id, amount, spent_on, memo
FROM transactions
ORDER BY spent_on DESC, id DESC
LIMIT 5;
```

- `SELECT id, member_id, amount, spent_on, memo`: 보고 싶은 다섯 컬럼.
- `FROM transactions`: 실제 거래 표에서 가져옵니다.
- `ORDER BY spent_on DESC, id DESC`: 날짜 내림차순(최신부터), 같은 날짜면 ID가 큰 거래부터.
- `LIMIT 5`: 위에서 다섯 건만 남깁니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py q01
```

**실행 결과** (금액 단위: 원)

| 거래 ID | 회원 ID | 금액 | 거래일 | 메모 |
| --- | --- | --- | --- | --- |
| 10 | 3 | 8,900 | 2026-11-21 | 간식 |
| 5 | 1 | 18,000 | 2026-11-18 | 저녁 |
| 6 | 2 | 25,000 | 2026-11-12 | 식료품 |
| 3 | 1 | 1,500 | 2026-11-05 | 버스 |
| 2 | 1 | 5,500 | 2026-11-04 | 커피 |

최신 거래는 11월 21일 간식입니다. 거래일을 `YYYY-MM-DD`로 통일했기 때문에 문자열을 날짜 순으로 비교할 수 있습니다.

### Q02 | 1만원 이상인 큰 거래 5건

**하고 싶은 일:** 10,000원 이상 거래 중 금액이 큰 5건.

실제 SQL — [`queries.sql`](queries.sql)

```sql
SELECT id, amount, memo
FROM transactions
WHERE amount >= 10000
ORDER BY amount DESC
LIMIT 5;
```

`WHERE amount >= 10000`으로 10,000원 이상을 고른 뒤, `ORDER BY amount DESC`로 금액이 큰 순서로 정렬하고 `LIMIT 5`로 다섯 건만 표시합니다. 수입을 제외하는 조건이 없으므로 월급과 용돈도 결과에 포함됩니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py q02
```

**실행 결과** (금액 단위: 원)

| 거래 ID | 금액 | 메모 |
| --- | --- | --- |
| 4 | 2,800,000 | 월급 |
| 8 | 200,000 | 용돈 |
| 9 | 59,000 | 교재 |
| 6 | 25,000 | 식료품 |
| 5 | 18,000 | 저녁 |

### Q03 | 회원01의 11월 거래

**하고 싶은 일:** 회원 1번의 2026년 11월 거래.

실제 SQL — [`queries.sql`](queries.sql)

```sql
SELECT id, amount, spent_on, memo
FROM transactions
WHERE member_id = 1
  AND spent_on >= '2026-11-01'
  AND spent_on < '2026-12-01'
ORDER BY spent_on DESC;
```

`WHERE member_id = 1`로 회원01을 선택하고 `AND`로 날짜 조건을 동시에 만족하도록 합니다. `>= '2026-11-01'`은 11월 1일을 포함하고 `< '2026-12-01'`은 12월 1일을 제외합니다. 이 범위에 들어가는 모든 11월 거래를 최신순으로 표시합니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py q03
```

**실행 결과** (금액 단위: 원)

| 거래 ID | 금액 | 거래일 | 메모 |
| --- | --- | --- | --- |
| 5 | 18,000 | 2026-11-18 | 저녁 |
| 3 | 1,500 | 2026-11-05 | 버스 |
| 2 | 5,500 | 2026-11-04 | 커피 |
| 1 | 12,000 | 2026-11-03 | 점심 |
| 4 | 2,800,000 | 2026-11-01 | 월급 |

수입·지출을 모두 조회하므로 월급을 포함하여 총 5건입니다. 이 회원·날짜 검색 조건이 나중에 만드는 복합 인덱스와 연결됩니다.

### Q04 | 커피라는 단어로 검색

**하고 싶은 일:** 메모에 '커피'가 포함된 거래.

실제 SQL — [`queries.sql`](queries.sql)

```sql
SELECT id, amount, memo
FROM transactions
WHERE memo LIKE '%커피%';
```

`LIKE`는 문자열이 일정한 모양과 맞는지 확인합니다. `%`는 앞뒤에 글자가 없거나 여러 글자가 있어도 된다는 뜻입니다. `LIKE '%커피%'`는 커피, 아침커피, 커피한잔 등을 찾는 조건입니다. 현재 샘플에서는 메모가 커피인 2번 거래만 발견됩니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py q04
```

**실행 결과** (금액 단위: 원)

| 거래 ID | 금액 | 메모 |
| --- | --- | --- |
| 2 | 5,500 | 커피 |

## 5. JOIN — 나누어 저장한 정보를 연결해서 보기

앞에서 거래에는 이름이 아닌 번호만 저장했습니다. JOIN(조인)은 이 번호를 기준으로 서로 다른 표를 연결하는 명령입니다.

`AS`는 별명(alias)을 붙이는 문법입니다. `transactions AS t`이면 `t.amount`는 거래 표의 amount 컬럼을 뜻합니다. `ON` 뒤에는 두 표가 어떤 조건으로 연결되는지 적습니다.

### INNER JOIN과 LEFT JOIN의 차이

![실제 분류와 거래를 INNER JOIN 및 LEFT JOIN으로 비교](docs/readme/60-join.svg)

**INNER JOIN**은 양쪽에 조건을 만족하는 짝이 있는 행만 남깁니다. **LEFT JOIN**은 왼쪽 표의 행을 모두 유지하며, 오른쪽에 짝이 없으면 오른쪽 컬럼을 NULL로 표시합니다. 한 분류에 거래가 여러 개면 그 분류는 거래 수만큼 결과에 반복됩니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py join
```

```text
[JOIN] INNER: 10 rows | LEFT: 13 rows
[JOIN] no transactions: 통신비, 쇼핑, 의료비
```

### Q05 | 거래에 회원 이름과 분류 이름 붙이기

**하고 싶은 일:** 거래 내역에 회원 이름과 분류 이름 연결.

실제 SQL — [`queries.sql`](queries.sql)

```sql
SELECT m.name, c.name, t.amount, t.spent_on
FROM transactions AS t
INNER JOIN members AS m ON t.member_id = m.id
INNER JOIN categories AS c ON t.category_id = c.id;
```

① 거래 표를 기준으로 시작합니다 (`FROM transactions AS t`). ② `t.member_id = m.id`로 회원을 연결합니다. ③ `t.category_id = c.id`로 분류를 연결합니다. ④ 회원명, 분류명, 금액, 거래일을 `SELECT`로 표시합니다.

예를 들어 거래 2번은 회원 번호 1과 분류 번호 3을 따라가 `회원01 / 카페 / 5,500원`이 됩니다. 이 쿼리는 ORDER BY가 없어 출력 순서가 보장되지는 않습니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py q05
```

**실행 결과** (금액 단위: 원)

| 회원 | 분류 | 금액 | 거래일 |
| --- | --- | --- | --- |
| 회원01 | 식비 | 12,000 | 2026-11-03 |
| 회원01 | 카페 | 5,500 | 2026-11-04 |
| 회원01 | 교통비 | 1,500 | 2026-11-05 |
| 회원01 | 급여 | 2,800,000 | 2026-11-01 |
| 회원01 | 식비 | 18,000 | 2026-11-18 |
| 회원02 | 식비 | 25,000 | 2026-11-12 |
| 회원02 | 문화생활 | 14,000 | 2026-10-19 |
| 회원02 | 용돈 | 200,000 | 2026-11-02 |
| 회원03 | 교육 | 59,000 | 2026-09-22 |
| 회원03 | 식비 | 8,900 | 2026-11-21 |

### Q06 | 식비 거래만 찾고 회원 이름 표시

**하고 싶은 일:** 식비 거래에 회원 이름 연결.

실제 SQL — [`queries.sql`](queries.sql)

```sql
SELECT m.name, t.amount, t.memo
FROM transactions AS t
INNER JOIN members AS m ON t.member_id = m.id
INNER JOIN categories AS c ON t.category_id = c.id
WHERE c.name = '식비';
```

Q05처럼 두 번 INNER JOIN으로 거래·회원·분류를 연결한 뒤 `WHERE c.name = '식비'`로 식비만 남깁니다. SELECT의 `m.name`은 회원 이름, `t.amount`는 거래 금액, `t.memo`는 거래 메모입니다. 식비 분류를 별도 관리하므로 회원 거래마다 분류 이름을 중복 저장할 필요가 없습니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py q06
```

**실행 결과** (금액 단위: 원)

| 회원 | 금액 | 메모 |
| --- | --- | --- |
| 회원01 | 12,000 | 점심 |
| 회원01 | 18,000 | 저녁 |
| 회원02 | 25,000 | 식료품 |
| 회원03 | 8,900 | 간식 |

### Q07 | 월별 예산에 회원과 분류 이름 붙이기

**하고 싶은 일:** 월별 예산에 회원 이름과 분류 이름 연결.

실제 SQL — [`queries.sql`](queries.sql)

```sql
SELECT m.name, c.name, b.month, b.limit_amount
FROM budgets AS b
INNER JOIN members AS m ON b.member_id = m.id
INNER JOIN categories AS c ON b.category_id = c.id;
```

이번에는 시작 표가 `transactions`가 아니라 `budgets AS b`입니다. `b.member_id`를 회원의 id에, `b.category_id`를 분류의 id에 연결합니다. `b.month`와 `b.limit_amount`는 실제 사용액이 아닌 계획 월과 예산 한도입니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py q07
```

**실행 결과** (금액 단위: 원)

| 회원 | 분류 | 월 | 예산 한도 |
| --- | --- | --- | --- |
| 회원01 | 식비 | 2026-11 | 300,000 |
| 회원01 | 교통비 | 2026-11 | 100,000 |
| 회원01 | 카페 | 2026-11 | 80,000 |
| 회원02 | 식비 | 2026-11 | 250,000 |
| 회원02 | 문화생활 | 2026-11 | 100,000 |
| 회원03 | 식비 | 2026-11 | 200,000 |
| 회원03 | 교육 | 2026-11 | 150,000 |
| 회원04 | 쇼핑 | 2026-11 | 200,000 |
| 회원05 | 통신비 | 2026-11 | 70,000 |
| 회원06 | 의료비 | 2026-11 | 100,000 |

### Q08 | 한 번도 사용하지 않은 카테고리

**하고 싶은 일:** 한 번도 거래에 사용되지 않은 카테고리.

실제 SQL — [`queries.sql`](queries.sql)

```sql
SELECT c.id, c.name
FROM categories AS c
LEFT JOIN transactions AS t ON c.id = t.category_id
WHERE t.id IS NULL;
```

① `FROM categories AS c`: 모든 분류를 왼쪽에 둡니다. ② `LEFT JOIN transactions AS t ON c.id = t.category_id`: 거래를 붙이되 거래가 없는 분류도 남깁니다. ③ `WHERE t.id IS NULL`: 거래가 연결되지 않은 분류만 선택합니다.

`NULL`은 `= NULL`이 아니라 `IS NULL`로 검사합니다. 거래의 PK인 `t.id`가 NULL인 것은 이 LEFT JOIN 결과에서 거래 짝이 없다는 뜻입니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py q08
```

**실행 결과**

| 분류 ID | 분류 이름 |
| --- | --- |
| 5 | 통신비 |
| 6 | 쇼핑 |
| 8 | 의료비 |

INNER JOIN으로 바꾸면 거래가 없는 분류가 처음부터 사라져 이 질문에 답할 수 없습니다.

## 6. 집계 — 데이터를 묶어서 계산하기

집계 함수는 여러 행을 한 개의 숫자로 요약합니다.

| 함수 | 의미 | 예 |
| --- | --- | --- |
| COUNT(*) | 행 수 | 거래 4건 → 4 |
| SUM(amount) | 합계 | 12,000 + 18,000 → 30,000 |
| AVG(amount) | 평균 | 30,000 / 2 → 15,000 |
| GROUP BY | 같은 기준을 한 묶음으로 | 회원별 또는 분류별 |

![실제 거래를 회원별로 그룹화한 지출 합계 계산](docs/readme/70-groupby.svg)

### Q09 | 회원별 지출 합계와 건수

**하고 싶은 일:** 회원별 지출 합계와 거래 건수.

실제 SQL — [`queries.sql`](queries.sql)

```sql
SELECT m.name,
       COUNT(*) AS transaction_count,
       SUM(t.amount) AS total_expense
FROM transactions AS t
JOIN members AS m ON t.member_id = m.id
JOIN categories AS c ON t.category_id = c.id
WHERE c.type = 'expense'
GROUP BY m.id, m.name
ORDER BY total_expense DESC;
```

① 거래, 회원, 분류를 JOIN으로 연결합니다 (`JOIN`만 쓰면 INNER JOIN입니다). ② `WHERE c.type = 'expense'`로 수입을 제외합니다. ③ `GROUP BY m.id, m.name`으로 회원별로 묶습니다. 이름이 같아도 회원 ID가 다르면 별도 그룹입니다. ④ `COUNT(*)`로 건수, `SUM(t.amount)`로 합계를 계산합니다. ⑤ `AS total_expense`라는 결과 컬럼 별명을 사용해 큰 순서로 정렬합니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py q09
```

**실행 결과** (금액 단위: 원)

| 회원 | 건수 | 지출 합계 |
| --- | --- | --- |
| 회원03 | 2 | 67,900 |
| 회원02 | 2 | 39,000 |
| 회원01 | 4 | 37,000 |

회원01은 12,000 + 5,500 + 1,500 + 18,000 = 37,000원입니다. 월급 2,800,000원은 수입이므로 제외합니다.

### Q10 | 카테고리별 평균 지출

**하고 싶은 일:** 카테고리별 평균 지출.

실제 SQL — [`queries.sql`](queries.sql)

```sql
SELECT c.name,
       AVG(t.amount) AS average_expense
FROM transactions AS t
JOIN categories AS c ON t.category_id = c.id
WHERE c.type = 'expense'
GROUP BY c.id, c.name
ORDER BY average_expense DESC;
```

거래와 분류를 연결하고 `expense`만 남긴 뒤 `GROUP BY c.id, c.name`으로 분류별 그룹을 만듭니다. `AVG(t.amount)`는 그룹마다 거래 금액의 평균을 계산합니다. 식비의 경우 12,000 + 18,000 + 25,000 + 8,900 = 63,900원, 4건으로 나누면 15,975원입니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py q10
```

**실행 결과** (금액 단위: 원)

| 분류 | 평균 지출 |
| --- | --- |
| 교육 | 59,000.0 |
| 식비 | 15,975.0 |
| 문화생활 | 14,000.0 |
| 카페 | 5,500.0 |
| 교통비 | 1,500.0 |

### Q11 | 월별 수입·지출 합계

**하고 싶은 일:** 월별 수입과 지출 합계.

실제 SQL — [`queries.sql`](queries.sql)

```sql
SELECT substr(t.spent_on, 1, 7) AS month,
       c.type,
       SUM(t.amount) AS total_amount
FROM transactions AS t
JOIN categories AS c ON t.category_id = c.id
GROUP BY substr(t.spent_on, 1, 7), c.type
ORDER BY month, c.type;
```

`substr(t.spent_on, 1, 7)`은 거래일 문자열의 첫 번째 글자부터 일곱 글자를 잘라 `2026-11` 같은 월을 추출합니다(SQLite에서 사용한 문자열 함수). `GROUP BY`에 월과 `c.type`을 함께 지정하면 같은 달이라도 수입과 지출이 따로 집계됩니다. `SUM`으로 각 그룹을 합산합니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py q11
```

**실행 결과** (금액 단위: 원)

| 월 | 유형 | 합계 |
| --- | --- | --- |
| 2026-09 | expense | 59,000 |
| 2026-10 | expense | 14,000 |
| 2026-11 | expense | 70,900 |
| 2026-11 | income | 3,000,000 |

11월에는 수입 3,000,000원과 지출 70,900원이 별도 행으로 나옵니다. 데이터가 없는 월·유형 조합은 표시되지 않습니다.

## 7. 서브쿼리 — 질문 안에서 기준을 계산하기

서브쿼리(Subquery)는 SQL 안에 들어가는 또 하나의 SQL입니다. 평균을 직접 숫자로 적어두면 데이터가 변경될 때 다시 계산해야 합니다. 괄호 안 SELECT로 기준을 계산하면 바뀐 데이터에도 같은 질문을 던질 수 있습니다.

![지출 8건의 평균을 계산하고 평균을 넘는 거래를 찾는 과정](docs/readme/71-subquery.svg)

### Q12 | 평균보다 큰 지출 찾기

**하고 싶은 일:** 평균 지출 금액보다 큰 거래 조회.

실제 SQL — [`queries.sql`](queries.sql)

```sql
SELECT t.id, t.amount, t.memo
FROM transactions AS t
JOIN categories AS c ON t.category_id = c.id
WHERE c.type = 'expense'
  AND t.amount > (
      SELECT AVG(t2.amount)
      FROM transactions AS t2
      JOIN categories AS c2
        ON t2.category_id = c2.id
      WHERE c2.type = 'expense'
  )
ORDER BY t.amount DESC;
```

① 괄호 안 SELECT에서 지출만 골라 `AVG(t2.amount)`를 구합니다. ② 바깥 SELECT에서도 지출만 골라 `t.amount > (평균)` 조건을 적용합니다. ③ 금액이 큰 순으로 정렬합니다.

지출 총액 143,900원 / 8건 = **17,987.5원**입니다. 저녁 18,000원은 평균보다 12.5원 크므로 포함됩니다. `t2`, `c2`는 안쪽 쿼리에 사용한 별명입니다. 설명은 결과를 이해하기 위한 논리적 흐름이며 엔진의 실제 실행 순서를 단정하는 것은 아닙니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py q12
```

**실행 결과** (금액 단위: 원)

| 거래 ID | 금액 | 메모 |
| --- | --- | --- |
| 9 | 59,000 | 교재 |
| 6 | 25,000 | 식료품 |
| 5 | 18,000 | 저녁 |

## 8. 변경과 검색 최적화 — UPDATE, DELETE, INDEX

지금까지는 기존 데이터를 읽기만 했습니다. 이제 데이터를 수정하고 삭제하거나 검색을 돕는 인덱스를 만듭니다. 수정·삭제에서 `WHERE`로 대상을 지정하는 것이 가장 중요합니다.

![수정 삭제 전후 확인과 인덱스 실행 계획](docs/readme/80-change-index.svg)

### Q13 | 커피 거래 금액 수정

커피 거래 2번의 금액을 5,500원에서 6,000원으로 변경합니다.

```sql
UPDATE transactions
SET amount = 6000
WHERE id = 2;
```

`UPDATE transactions`는 수정 대상 표, `SET amount = 6000`은 새 값, `WHERE id = 2`는 수정 대상 행입니다. PK로 대상을 한 건만 지정합니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py q13
```

| 수정 전 | 수정 후 |
| --- | --- |
| 5,500원 | 6,000원 |

### Q14 | 거래 10번 삭제

간식 거래 10번을 삭제합니다.

```sql
DELETE FROM transactions
WHERE id = 10;
```

`DELETE FROM transactions`는 거래 표의 행을 삭제하는 명령입니다. `WHERE id = 10`으로 지정한 행만 지웁니다. 삭제 성공 여부는 삭제 후 해당 번호의 행 수를 세어 확인합니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py q14
```

| 삭제 전 | 삭제 후 |
| --- | --- |
| 1건 | 0건 |

### WHERE를 빠뜨리면?

`UPDATE transactions SET amount = 1000;`처럼 조건을 생략하면 표 전체가 대상이 됩니다. 아래 안전한 실험은 먼저 Q13과 Q14를 실행하여 9건을 남긴 후 WHERE 없는 UPDATE를 실행합니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py unsafe
```

```text
[CAUTION] UPDATE without WHERE changed all 9/9 remaining rows in memory
```

이처럼 데이터를 변경하기 전에는 WHERE 조건으로 조회하여 대상이 정확한지 확인하는 습관이 중요합니다. 실제 파일 DB가 아닌 임시 DB에서만 실험합니다.

### Q15 | INDEX로 회원별 기간 검색에 대비하기

인덱스는 책의 색인과 비슷합니다. 데이터가 많아지면 처음부터 모든 행을 검색하기보다 검색 조건에 알맞은 인덱스를 사용하는 편이 효율적일 수 있습니다.

```sql
CREATE INDEX IF NOT EXISTS idx_transactions_member_date
ON transactions (member_id, spent_on);
```

`CREATE INDEX`는 인덱스를 만들라는 명령입니다. 이름은 `idx_transactions_member_date`이며, `ON transactions (member_id, spent_on)`은 거래 표에서 회원 번호를 먼저, 거래일을 다음 기준으로 하는 복합 인덱스입니다. Q03과 같은 회원별 기간 조회에서 사용할 수 있도록 설계했습니다. `IF NOT EXISTS`는 같은 이름의 인덱스가 이미 있다면 생성을 생략합니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py q15
```

| 생성 전 | 생성 후 |
| --- | --- |
| SCAN transactions | SEARCH transactions USING COVERING INDEX idx_transactions_member_date |

시연은 `EXPLAIN QUERY PLAN SELECT id FROM transactions WHERE member_id=1 AND spent_on >= '2026-11-01'`의 실행 계획을 전후로 비교합니다. Q03과 같은 회원·날짜 검색 패턴의 단순화된 예입니다. SCAN은 전체 테이블 검색, SEARCH는 조건에 맞는 범위를 인덱스로 찾는 방식입니다. COVERING INDEX는 이 시연에서 필요한 컬럼을 인덱스만으로 얻을 수 있음을 뜻합니다.

이 결과는 Windows에서 확인한 실행 계획입니다. 10건의 데이터로 속도 개선율을 측정하지는 않았습니다. 인덱스는 추가 공간과 쓰기 시 유지 비용도 필요하므로 자주 사용하는 검색 조건에 맞춰 선택합니다.

---

## 9. 같은 데이터로 분석하기 — 추가 SQL

필수 15개와 별개로 [`docs/bonus_queries.sql`](docs/bonus_queries.sql)에 네 가지 추가 SQL을 보관합니다.

### 9-1. 같은 질문을 다른 방법으로 해결하기

Q08은 LEFT JOIN 뒤에 `IS NULL`로 거래가 없는 분류를 찾았습니다. 아래는 `NOT EXISTS`를 이용하는 방법입니다.

```sql
SELECT c.id, c.name
FROM categories AS c
WHERE NOT EXISTS (
    SELECT 1 FROM transactions AS t WHERE t.category_id = c.id
);
```

각 분류마다 해당 번호를 가진 거래가 존재하는지 확인합니다. `NOT EXISTS`는 조건에 맞는 행이 없을 때 참입니다. `SELECT 1`은 존재 여부만 확인하는 표현입니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py compare
```

두 방법 모두 통신비, 쇼핑, 의료비를 찾습니다. 같은 결과를 내지만 SQL 표현 방식이 다르며 어느 것이 더 빠른지는 데이터와 실행 계획을 확인해야 합니다.

### 9-2. 용돈기입장 미니 리포트

![월별 지출 추이와 상위 지출 및 예산 사용률](docs/readme/90-report.svg)

**직접 실행 — PowerShell**

```powershell
py docs/demo.py report
```

| 지표 | SQL 원리 | 실제 주요 결과 |
| --- | --- | --- |
| 월별 지출 추이 | 월별 GROUP BY + SUM | 9월 59,000원 / 10월 14,000원 / 11월 70,900원 |
| 지출 상위 3개 분류 | 분류별 SUM + ORDER BY + LIMIT | 식비 63,900원 / 교육 59,000원 / 문화생활 14,000원 |
| 11월 예산 사용률 | 회원·분류·월을 기준으로 LEFT JOIN + 계산 | 회원01 식비 30,000 / 300,000 = 10% |

예산 사용률은 `COALESCE(SUM(t.amount), 0)`으로 거래가 없는 예산의 사용 금액을 0으로 표시합니다. `CASE WHEN`은 예산 한도가 0이면 0으로 나누지 않도록 NULL을 반환합니다. `ROUND(..., 1)`은 소수 첫째 자리까지 반올림합니다. 현재 샘플은 모든 예산이 지출 분류에 해당합니다. 이 추가 SQL은 별도로 수입 분류를 제한하지 않으므로 실제 서비스에서 지출 전용 예산을 보장하려면 규칙을 추가해야 합니다.

## 10. Python 시연 프로그램 — SQL은 어디에서 실행되는가?

시연 명령 `py docs/demo.py q08`에서 `py`는 Python 실행, `docs/demo.py`는 파일 위치, `q08`은 실행할 SQL 번호입니다. Python이 SQL 문법을 대신 처리하는 것이 아닙니다. SQLite 엔진에 SQL을 전달하고 결과를 화면에 출력하는 역할입니다.

```mermaid
flowchart TD
    A[PowerShell에서 명령 입력] --> B[main: 옵션 선택]
    B --> C[open_demo_db: 임시 SQLite 연결]
    C --> D[schema.sql: 테이블 생성]
    D --> E[data.sql: 데이터 입력]
    E --> F[load_queries: 원본 SQL 읽기]
    F --> G[run_query: SQLite에서 SQL 실행]
    G --> H[결과 출력 또는 비교]
    H --> I[임시 DB 연결 닫기]
```

실제 [`docs/demo.py`](docs/demo.py)에 들어 있는 함수들입니다.

| 함수 | 역할 | 무엇을 사용하는가 |
| --- | --- | --- |
| main() | 명령어에 따라 실행 기능 선택 | sys.argv, actions |
| open_demo_db() | 임시 DB를 열고 테이블과 샘플 데이터 준비 | sqlite3.connect, Path.read_text, executescript |
| load_queries() | Q01~Q15 원본 SQL을 분리해 읽기 | re.split |
| run_query() | SQL 실행, 변경 명령은 실행 후 확인값 조회 | db.execute, fetchall, fetchone |
| show_query() | 선택한 SQL과 실행 결과 출력 | open_demo_db, load_queries, run_query |
| verify_all() | 15개 쿼리 순차 실행 후 기록 비교 | run_query, results/sql-results.txt |
| show_schema(), show_rules(), show_fk() | 구조·규칙·외래키 동작 확인 | SQLite PRAGMA, IntegrityError |
| show_join(), show_compare(), show_report() | 조인·보너스 분석 실행 | 원본 및 추가 SQL |

위 함수는 이번 프로젝트에서 직접 작성한 함수입니다. `sqlite3`, `pathlib`, `re`, `sys`, `contextlib`는 Python 표준 라이브러리입니다. `print()`는 Python 기본 함수이고, `execute()`, `fetchall()`, `fetchone()`은 sqlite3 객체에서 제공하는 메서드입니다.

### 왜 임시 메모리 DB를 사용할까요?

실행할 때 `sqlite3.connect(":memory:")`로 새 DB를 만듭니다. 이 연결에 원본 스키마와 샘플을 실행한 후 시연을 진행하고 연결을 닫습니다. 그래서 Q13으로 금액을 고쳐도 다음번 `q13`을 실행하면 다시 5,500원부터 시작합니다. 전체 검증 모드에서는 한 임시 DB 안에서 Q01~Q15를 순서대로 실행합니다.

이 도구는 제출용 SQL의 재현을 돕는 프로그램이며 웹 서버나 백엔드 프레임워크가 아닙니다.

## 11. 전체 결과 검증

[`results/sql-results.txt`](results/sql-results.txt)는 Q01~Q15의 실제 실행 결과를 한 줄씩 저장한 파일입니다. 전체 시연 모드는 원본 SQL을 다시 읽고 실행하여 결과 파일과 비교합니다. Q13~Q15는 실행 후 확인값을 비교합니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py
```

```text
[DATA] members: 10 rows
[DATA] categories: 10 rows
[DATA] transactions: 10 rows
[DATA] budgets: 10 rows
PASS Q01. 최근 거래 5건 조회
...
PASS Q15. 회원별 기간 검색을 위한 인덱스 생성
[RESULT] 15/15 SQL queries match results/sql-results.txt
```

위 결과는 Windows PowerShell에서 직접 확인했습니다. 개별 LEFT JOIN, 제약조건, UPDATE, DELETE, INDEX도 확인했습니다.

잘못된 명령어를 입력하면 사용법을 안내하고 정상 종료가 아닌 종료코드를 반환합니다.

**직접 실행 — PowerShell**

```powershell
py docs/demo.py not-a-command
```

```powershell
$LASTEXITCODE
```

예상 종료코드는 2입니다. 이 명령은 실제 데이터를 변경하지 않습니다.

## 12. 파일 구성과 구현 범위

| 파일 | 역할 |
| --- | --- |
| [`schema.sql`](schema.sql) | 테이블 4개와 키·제약조건 설계 |
| [`data.sql`](data.sql) | 샘플 데이터 40건 입력 |
| [`queries.sql`](queries.sql) | 핵심 SQL 15개 |
| [`results/sql-results.txt`](results/sql-results.txt) | SQL 15개 실행 기록 |
| [`docs/demo.py`](docs/demo.py) | 원본 SQL 실행 및 비교 시연 |
| [`docs/bonus_queries.sql`](docs/bonus_queries.sql) | 추가 SQL 4개 |
| [`docs/시연_명령어.txt`](docs/시연_명령어.txt) | 시연 명령 모음 |
| [`docs/검수_결과.md`](docs/검수_결과.md) | 구현 검증 기록 |
| [`docs/readme/`](docs/readme/) | 설계를 이해하기 위한 시각 자료 |

### 구현 범위 요약

| 구분 | 구현 내용 |
|---|---|
| 설계 | 테이블 4개, PK 4개, FK 4개, 1:N 관계 4개 |
| 데이터 | 테이블별 10건, 총 40건 |
| 기본 조회 | Q01~Q04: WHERE, ORDER BY, LIMIT, LIKE |
| 연결 | Q05~Q08: INNER JOIN, LEFT JOIN |
| 집계 | Q09~Q11: COUNT, SUM, AVG, GROUP BY |
| 서브쿼리 | Q12: 평균보다 큰 지출 |
| 변경 | Q13~Q14: UPDATE, DELETE |
| 인덱스 | Q15: 회원 번호와 거래일 복합 인덱스 |
| 추가 분석 | JOIN/NOT EXISTS 비교, 지출 리포트 3개 |

현재는 SQL 중심의 학습 프로젝트입니다. 웹 화면, 로그인, B2-1 앱과의 자동 연동, 엄격한 날짜 검증, 대용량 벤치마크는 구현 범위가 아닙니다. 제약조건을 통해 관계를 보호하고, 실제 데이터를 SQL로 조회·연결·계산할 수 있다는 것이 핵심입니다.

**결론:** 흩어진 정보를 네 개의 테이블에 나누어 저장하고 PK/FK로 관계를 보호합니다. SQL로 필요한 정보를 다시 연결하거나 묶어 계산하며, 기존 기록을 안전하게 수정·삭제하고 검색에 적합한 인덱스를 적용할 수 있습니다.

---

## 13. 실제 실행 결과 및 검증 자료

Windows PowerShell에서 원본 SQL을 실행하여 결과를 확인했습니다.

| 검증 항목 | 실행 화면 |
| --- | --- |
| SQL 15개 전체 검증 | [실행 결과](results/01-all-sql-verification.png) |
| 테이블 구조 및 제약조건 | [실행 결과](results/02-schema-constraints.png) |
| 기본 조회 Q01~Q04 | [실행 결과](results/03-basic-select.png) |
| JOIN Q05~Q08 | [실행 결과](results/04-join.png) |
| 집계 및 서브쿼리 Q09~Q12 | [실행 결과](results/05-aggregate-subquery.png) |
| 수정·삭제·인덱스 Q13~Q15 | [실행 결과](results/06-update-delete-index.png) |
| 추가 SQL 및 미니 리포트 | [실행 결과](results/07-bonus-report.png) |

### 전체 SQL 검증 결과

![SQL 15개 실행 검증](results/01-all-sql-verification.png)

### 테이블 구조 및 데이터 무결성 검증

![테이블 구조 및 제약조건 검증](results/02-schema-constraints.png)

### 검증 기록

- [SQL 15개 실행 결과 텍스트](results/sql-results.txt)
- [실제 실행 및 무결성 검증 로그](results/validation-log.txt)

모든 시연은 독립된 임시 메모리 데이터베이스에서 실행하므로 기존 데이터베이스와 원본 SQL은 변경되지 않습니다.