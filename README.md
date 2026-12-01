# CODYSSEY B6-1 | SQL로 만드는 용돈기입장 데이터베이스

> **한 문장 소개:** 용돈기입장을 **회원·카테고리·거래·예산** 네 개의 관계형 테이블로 나누고, **15개 SQL로 조회·연결·집계·수정·삭제·인덱스**를 실습한 프로젝트입니다.
>
> **실제 구현:** 테이블 4개 · PK 4개 · FK 4개 · 샘플 40건 · Q01~Q15 · 결과 텍스트 15개.  
> **환경:** Windows PowerShell · Python 내장 `sqlite3` · SQLite · **웹/API 프레임워크 사용 없음**.  
> **관계:** 기존 B2-1 용돈기입장의 **주제를 바탕으로 한 별도 SQL 실습**입니다. B2-1의 파일을 자동 이전하거나 앱의 저장소를 교체한 것은 아닙니다.

<p align="center"><img src="docs/readme/00-overview.svg" width="100%" alt="네 개의 테이블과 15개 SQL의 전체 구조"></p>

## 0. 먼저 보기: 해설 영상 두 버전

**두 영상은 모두 사용자가 제공한 Claude V5 영상의 동일한 1920×1080 화면(11분 6.9초)을 사용합니다.** 한국어 내레이션과 선택형 자막을 이용해 공부할 수 있고, 무음본은 화면을 멈춰 직접 설명할 때 씁니다. 실제 터미널을 녹화한 영상이 아니라, **검증한 SQL과 결과를 설명하는 교육용 영상**입니다.

| 영상 | 용도 | 내용 |
|---|---|---|
| [▶ **한국어 음성 해설 V5**](docs/media/b6-1-v5-voice.mp4) | 개인 학습·복습 | 한국어 내레이션 · 자막 트랙 |
| [▶ **무음 V5**](docs/media/b6-1-v5-silent.mp4) | 발표·교육 현장 | 같은 영상 화면 · 음성 없음 · 자막 트랙 |

[영상 표지](docs/readme/v5-cover.jpg) · [한국어 자막 원본](docs/media/b6-1-v5-subtitles.srt) · [영상과 시연 명령어 연결표](docs/시연_명령어.txt)

> **영상의 표현 보충:** 03:44 부근의 “이름이 비어 있으면 NOT NULL이 막는다”는 **SQL의 `NULL`인 경우**를 말합니다. `''`(빈 문자열)은 `NULL`과 다르며, **현재 `name TEXT NOT NULL`만으로는 빈 문자열을 차단하지 않습니다.** 또한 날짜를 `YYYY-MM-DD` 형식의 `TEXT`로 **입력한** 것이지, 현재 스키마가 날짜 형식까지 엄격히 검사하는 것은 아닙니다.
>
> 외부 강의용 배포 전에는 사용한 영상·음성·이미지·폰트의 이용 조건을 별도로 확인하세요.

### 영상 목차 · 화면과 실제 시연 명령 연결

영상은 개념을 설명하고, 아래 PowerShell 명령은 **같은 원본 SQL을 실제로 실행**합니다. 영상에서 보이는 SQL은 `schema.sql`·`queries.sql` 또는 `docs/bonus_queries.sql`에 대응하며, 확인용 Python은 `docs/demo.py`입니다.

| V5 시각 | 영상 설명 | 같은 내용을 실제 실행하기 |
|---|---|---|
| [00:00](docs/media/b6-1-v5-voice.mp4#t=0) | 전체 과제, 제출 파일 4종 | `py docs/demo.py schema` |
| [00:53](docs/media/b6-1-v5-voice.mp4#t=53) | 엑셀 한 장과 관계형 DB의 차이 | 아래 [1장](#1-왜-테이블을-나눴을까요) |
| [01:40](docs/media/b6-1-v5-voice.mp4#t=100) | 테이블 4개, PK·FK, 1:N | `py docs/demo.py schema` |
| [02:53](docs/media/b6-1-v5-voice.mp4#t=173) | INTEGER와 TEXT, 날짜 정렬 | `py docs/demo.py q03` |
| [03:36](docs/media/b6-1-v5-voice.mp4#t=216) | NOT NULL·UNIQUE·CHECK·FK | `py docs/demo.py rules` · `py docs/demo.py fk` · `py docs/demo.py fkoff` |
| [04:44](docs/media/b6-1-v5-voice.mp4#t=284) | 부모부터 입력하는 순서, 데이터 40건 | `py docs/demo.py schema` |
| [05:04](docs/media/b6-1-v5-voice.mp4#t=304) | WHERE·ORDER BY·LIMIT·LIKE | `py docs/demo.py q01` · `py docs/demo.py q03` · `py docs/demo.py q04` |
| [05:40](docs/media/b6-1-v5-voice.mp4#t=340) | INNER JOIN 10행과 LEFT JOIN 13행 | `py docs/demo.py join` · `py docs/demo.py q08` · `py docs/demo.py compare` |
| [06:41](docs/media/b6-1-v5-voice.mp4#t=401) | COUNT·SUM·AVG·GROUP BY | `py docs/demo.py q09` · `py docs/demo.py q10` · `py docs/demo.py q11` |
| [07:21](docs/media/b6-1-v5-voice.mp4#t=441) | 평균보다 큰 거래, 서브쿼리 | `py docs/demo.py q12` |
| [08:02](docs/media/b6-1-v5-voice.mp4#t=482) | UPDATE·DELETE·INDEX | `py docs/demo.py q13` · `py docs/demo.py q14` · `py docs/demo.py unsafe` · `py docs/demo.py q15` |
| [09:25](docs/media/b6-1-v5-voice.mp4#t=565) | 월별 지출·카테고리 순위·예산 사용률 | `py docs/demo.py report` |
| [09:54](docs/media/b6-1-v5-voice.mp4#t=594) | 구현 내용 종합 | `py docs/demo.py` → **15/15** |

---

## 빠른 시연: README를 따라 직접 실행하기

**실행 위치는 이 저장소의 최상위 폴더(`schema.sql`과 `README.md`가 함께 있는 폴더)**입니다. VS Code에서 그 폴더를 열고 **터미널 → 새 터미널 → PowerShell**을 선택하세요. 화면에서 `PS ...\codyssey-b6-1-sql>`처럼 보이면 정상입니다.

### 준비 확인

```powershell
Get-Location
Test-Path .\schema.sql
Test-Path .\docs\demo.py
py --version
```

`Test-Path` 두 개는 모두 `True`여야 합니다. `False`라면 다른 폴더에 있거나 `docs`를 아직 복사하지 않은 상태입니다. **다른 폴더에서 실행하지 마세요.**

### ① 구조·데이터: 네 테이블이 어떻게 연결되나요?

[구조 그림 크게 보기](docs/readme/20-erd.svg) · [실제 코드 `schema.sql`](schema.sql) · [샘플 입력 `data.sql`](data.sql)

```powershell
py docs/demo.py schema
```

**보일 결과:** `members`, `categories`, `transactions`, `budgets` 각각 **10 rows**, 총 **FK 4개**, `FK enabled=1`, `violations=0`.

**설명할 말:** “회원과 카테고리가 부모 표입니다. 거래와 예산은 회원 번호와 카테고리 번호를 외래키로 참조해서, **1명에 여러 거래**가 연결되도록 만들었습니다.”

### ② 무결성: 잘못된 입력을 어떻게 막나요?

[제약조건 그림](docs/readme/30-rules.svg) · [실제 코드 `schema.sql`](schema.sql)

```powershell
py docs/demo.py rules
py docs/demo.py fk
```

**보일 결과:** `NOT NULL`, `UNIQUE`, `CHECK`, `FOREIGN KEY`가 잘못된 값을 차단해 각각 `PASS`가 나옵니다. 회원 `999`를 참조한 거래는 거절되지만, **회원 11번을 먼저 넣으면 같은 번호의 거래를 저장할 수 있습니다.**

**설명할 말:** “제약조건은 문제가 생기면 뒤늦게 고치는 것이 아니라, **저장할 때부터 잘못된 데이터가 들어오는 것을 막는 규칙**입니다. SQLite에서는 `PRAGMA foreign_keys = ON`으로 FK 검사를 켰습니다.”

### ③ JOIN: 거래가 없는 분류는 어떻게 찾나요?

[JOIN 그림](docs/readme/60-join.svg) · [Q08 실제 SQL](queries.sql)

```powershell
py docs/demo.py join
py docs/demo.py q08
```

**보일 결과:** 연결된 거래만 찾는 INNER JOIN **10행** / 왼쪽 분류를 모두 남기는 LEFT JOIN **13행**. Q08의 답은 **통신비·쇼핑·의료비 3개**입니다.

**설명할 말:** “INNER JOIN은 두 표에 짝이 있는 행만 보고, LEFT JOIN은 왼쪽 분류를 모두 남깁니다. 거래 칸이 `NULL`인 분류만 고르면 한 번도 사용하지 않은 분류를 찾을 수 있습니다.”

### ④ GROUP BY: 누가 가장 많이 썼나요?

[집계 그림](docs/readme/70-groupby.svg) · [Q09 실제 SQL](queries.sql)

```powershell
py docs/demo.py q09
```

**보일 결과:** 회원03 `2건 / 67,900원`, 회원02 `2건 / 39,000원`, 회원01 `4건 / 37,000원`.

**설명할 말:** “먼저 `expense`만 골라 수입을 제외하고, 회원별로 묶습니다. `COUNT`는 건수, `SUM`은 합계를 구합니다.”

### ⑤ 서브쿼리: 평균보다 큰 지출은 무엇인가요?

[서브쿼리 그림](docs/readme/71-subquery.svg) · [Q12 실제 SQL](queries.sql)

```powershell
py docs/demo.py q12
```

**보일 결과:** 지출 평균 **17,987.5원** / 평균 초과 **교재 59,000원 · 식료품 25,000원 · 저녁 18,000원**.

**설명할 말:** “안쪽 SQL이 지출 8건의 평균을 먼저 구하고, 바깥 SQL이 그보다 큰 지출만 보여 줍니다. 평균을 직접 적지 않으므로 데이터가 바뀌어도 다시 계산됩니다.”

### ⑥ 안전한 수정·삭제와 인덱스

[수정·인덱스 그림](docs/readme/80-change-index.svg) · [Q13~Q15 실제 SQL](queries.sql)

```powershell
py docs/demo.py q13
py docs/demo.py q14
py docs/demo.py q15
```

**보일 결과:** 거래 2번 **5,500원 → 6,000원**, 거래 10번 **1건 → 0건**, 인덱스 전 `SCAN` → 인덱스 후 `SEARCH ... USING COVERING INDEX`(시험한 SQLite 환경 기준).

**설명할 말:** “UPDATE와 DELETE에 `WHERE`로 대상 ID를 지정했습니다. 인덱스는 회원 번호와 거래일을 자주 함께 검색하기 때문에 만들었습니다. 데이터가 적어서 실제 속도 향상을 단정하지는 않습니다.”

> **안전:** 각 명령은 매번 **새로운 SQLite `:memory:` 데이터베이스**를 만들어 실행합니다. 예를 들어 `q13`에서 고친 내용은 다음 `q14` 명령에는 남지 않습니다. 기존 `budget.db`나 제출 SQL을 고치지 않습니다.

### ⑦ 전체 SQL 15개와 실행 결과 대조

```powershell
py docs/demo.py
```

**마지막 줄:**

```text
[RESULT] 15/15 SQL queries match results/sql-results.txt
```

**설명할 말:** “실제 제출한 세 SQL 파일을 다시 읽어 15개를 순서대로 실행했습니다. 조회 결과는 그대로 비교했고, 수정·삭제·인덱스는 **실행 뒤 확인한 값**을 비교해 기록 15줄과 일치하는지 검사했습니다.”

선택적으로 `git status --short`를 실행하여 **시연 후 원본 파일에 변경이 없는지** 확인합니다. 정상 상태라면 아무 내용도 출력되지 않습니다.

---

## 1. 왜 테이블을 나눴을까요?

<p align="center"><img src="docs/readme/10-excel-vs-db.svg" width="100%" alt="하나의 큰 표와 네 테이블로 나눈 DB 비교"></p>

엑셀 한 표에 회원 이름·이메일·거래·예산을 반복 저장하면 이메일을 바꿀 때 여러 줄을 수정하게 됩니다. 관계형 데이터베이스에서는 **회원 정보를 `members`에 한 번만 저장하고**, 거래에는 회원의 `id`를 기록합니다. 키(PK/FK)와 제약조건으로 관계가 올바른지 확인할 수 있습니다.

**엑셀도 충분히 많은 데이터를 다룰 수 있습니다.** 이 미션에서 비교하는 핵심은 데이터양이 아니라 **테이블 사이의 관계를 선언하고 제약조건으로 보호하는 구조**입니다.

## 2. 실제 데이터 모델: PK·FK·1:N

<p align="center"><img src="docs/readme/20-erd.svg" width="100%" alt="members categories transactions budgets 테이블 관계도"></p>

| 테이블 | 역할 | PK | 다른 테이블을 가리키는 FK | 데이터 |
|---|---|---|---|---:|
| `members` | 회원 | `id` | 없음 | 10건 |
| `categories` | 수입·지출 분류 | `id` | 없음 | 10건 |
| `transactions` | 실제 거래 | `id` | `member_id` → `members.id`, `category_id` → `categories.id` | 10건 |
| `budgets` | 월별 예산 계획 | `id` | `member_id` → `members.id`, `category_id` → `categories.id` | 10건 |

- **PK(기본키):** 사람마다 다른 고유 번호처럼 한 행을 구별합니다.
- **FK(외래키):** 다른 표를 찾아가는 주소입니다. 가리키는 번호가 실제로 존재해야 합니다.
- **1:N(일 대 다):** 회원01이 점심·커피·버스·월급·저녁 **5건**의 거래를 가질 수 있습니다.
- **거래와 예산 분리:** 이미 쓴 돈(거래)과 앞으로 쓸 수 있도록 정한 금액(예산)은 다른 정보입니다.

네 개의 FK가 `transactions`와 `budgets`에서 부모 테이블을 가리킵니다. [`schema.sql`](schema.sql)의 `CREATE TABLE`을 직접 확인하세요.

### 타입과 날짜의 설계 이유

`id`, `amount`는 `INTEGER`(정수)로 저장했습니다. 원화 샘플은 원 단위 정수이므로 금액 합계를 계산하기 쉽습니다. 회원 이름·이메일·메모와 거래일은 `TEXT`를 사용했습니다. 날짜를 `YYYY-MM-DD` 순서로 일관되게 기록하면 **문자열 정렬과 범위 비교가 날짜 순서와 일치**합니다.

> **현재 구현의 한계:** `spent_on TEXT NOT NULL`은 값이 `NULL`인지 검사할 뿐, `2026-99-99` 같은 잘못된 날짜를 자동 차단하지 않습니다. 또한 날짜 부분을 잘라 월을 만드는 `substr()`와 `PRAGMA foreign_keys`는 **SQLite에서 사용한 문법**입니다.

## 3. 데이터 무결성: 잘못된 기록 방지

<p align="center"><img src="docs/readme/30-rules.svg" width="100%" alt="NOT NULL UNIQUE CHECK FOREIGN KEY 검증 구조"></p>

| 규칙 | 실제 선언 예 | 데이터베이스가 차단하는 예 |
|---|---|---|
| `NOT NULL` | `name TEXT NOT NULL` | `name = NULL` |
| `UNIQUE` | `email TEXT ... UNIQUE` | 같은 이메일 재등록 |
| `CHECK` | `amount > 0` | 거래 금액 0원·음수 |
| `CHECK` | `type IN ('income','expense')` | 분류 종류의 잘못된 문자 |
| `FOREIGN KEY` | `member_id REFERENCES members(id)` | 없는 회원 999번의 거래 |

**중요한 차이:** `NULL`(값 자체가 없음)과 `''`(글자 길이가 0인 문자열)은 다릅니다. `NOT NULL`은 전자를 차단하지만 후자는 허용할 수 있습니다. 빈 문자열까지 막으려면 별도의 `CHECK(length(trim(name)) > 0)` 같은 규칙이 필요합니다. 이는 개선 가능 사항이며 **현재 스키마에 추가했다고 주장하지 않습니다.**

```powershell
py docs/demo.py rules
py docs/demo.py fk
py docs/demo.py fkoff
```

`fkoff`는 **임시 DB에서만** FK 검사를 의도적으로 꺼서 잘못된 거래가 들어갈 수 있다는 것을 보여주는 교육 시연입니다. 실제 프로젝트는 항상 FK 검사를 켠 상태로 실행합니다.

## 4. 입력 순서와 데이터 40건

<p align="center"><img src="docs/readme/40-order.svg" width="100%" alt="부모 테이블을 먼저 입력하는 흐름"></p>

[`data.sql`](data.sql)은 `members` 10건 → `categories` 10건 → `transactions` 10건 → `budgets` 10건 순서로 `INSERT`합니다. 외래키를 참조하는 거래·예산은 **부모 행이 먼저 있어야** 저장됩니다. 개인정보가 아닌 가상 테스트 데이터를 사용했습니다.

## 5. SQL 15개: 실제 소스와 결과

**모든 SQL의 실행 파일은 [`queries.sql`](queries.sql)입니다.** 각 쿼리 위에는 역할을 설명하는 `-- Q01. ...` 주석이 있습니다. 실행 후 값은 [`results/sql-results.txt`](results/sql-results.txt)에 15줄로 기록했습니다.

| 분류 | SQL | 실제 질문 | 주요 문법·확인값 |
|---|---|---|---|
| 기본 조회 | Q01 | 최근 거래 다섯 건? | `ORDER BY spent_on DESC`, `LIMIT 5` |
| 기본 조회 | Q02 | 1만원 이상 큰 거래 다섯 건? | `WHERE amount >= 10000`, 정렬, `LIMIT` |
| 기본 조회 | Q03 | 회원01의 11월 거래? | 날짜 범위, **수입 포함 5건** |
| 기본 조회 | Q04 | 메모에 커피가 포함된 거래? | `LIKE '%커피%'` → 거래2, 5,500원 |
| JOIN | Q05 | 거래에 회원명·분류명 붙이기 | 두 번의 `INNER JOIN` |
| JOIN | Q06 | 식비 거래의 회원명은? | `INNER JOIN` + 식비 조건 |
| JOIN | Q07 | 예산에 회원명·분류명 붙이기 | 두 번의 `INNER JOIN` |
| JOIN | Q08 | 거래가 없는 분류는? | `LEFT JOIN ... IS NULL` → **3건** |
| 집계 | Q09 | 회원별 지출 건수·합계? | `COUNT`, `SUM`, `GROUP BY` → 회원03 67,900원 |
| 집계 | Q10 | 분류별 평균 지출? | `AVG`, `GROUP BY` → 식비 15,975원 |
| 집계 | Q11 | 월별 수입·지출 합계? | `substr`, `SUM`, `GROUP BY` → 11월 지출 70,900원 |
| 서브쿼리 | Q12 | 평균보다 큰 지출은? | 안쪽 `AVG` 17,987.5원 → 3건 |
| 변경 | Q13 | 거래2 금액 수정? | `UPDATE ... WHERE id=2` → 6,000원 |
| 변경 | Q14 | 거래10 삭제? | `DELETE ... WHERE id=10` → 0건 |
| 인덱스 | Q15 | 회원별 날짜 검색 최적화? | `CREATE INDEX ... (member_id, spent_on)` |

### Q08의 핵심 코드: LEFT JOIN

```sql
SELECT c.id, c.name
FROM categories AS c
LEFT JOIN transactions AS t ON c.id = t.category_id
WHERE t.id IS NULL;
```

**풀이:** 모든 분류를 왼쪽에 놓고 거래와 연결합니다. 거래가 없으면 `t.id`가 `NULL`이므로 그 행만 골라 **통신비·쇼핑·의료비**를 찾습니다.

### Q09의 핵심 코드: GROUP BY

```sql
SELECT m.name, COUNT(*) AS transaction_count, SUM(t.amount) AS total_expense
FROM transactions AS t
JOIN members AS m ON t.member_id = m.id
JOIN categories AS c ON t.category_id = c.id
WHERE c.type = 'expense'
GROUP BY m.id, m.name
ORDER BY total_expense DESC;
```

**풀이:** 회원·분류 표를 연결하고 **지출만** 선택한 다음 회원별로 묶어 건수와 합계를 구합니다. 월급·용돈 같은 **수입은 지출 합계에서 제외**합니다.

### Q12의 핵심: 안쪽 평균을 바깥쪽 조건에 사용

[Q12 전체 SQL](queries.sql)은 지출 평균을 구하는 `SELECT AVG(...)`를 괄호 안에 넣었습니다. 이를 기준으로 `t.amount > (안쪽 SQL)`을 비교합니다. **지출 8건의 합계 143,900원 ÷ 8 = 17,987.5원**입니다.

### Q13~Q15: 값을 바꿀 때의 안전장치

**Q13**은 `WHERE id=2`로 거래 하나만 수정하고, **Q14**는 `WHERE id=10`으로 거래 하나만 지웁니다. `WHERE`가 없으면 해당 명령의 **전체 행**이 바뀌거나 삭제될 수 있습니다.

```powershell
py docs/demo.py unsafe
py docs/demo.py q15
```

`unsafe`는 Q13과 Q14를 적용한 뒤 남은 9건에 **WHERE 없는 UPDATE를 일부러 실행하는 임시 DB 시연**입니다. 따라서 결과가 9/9건 변경으로 나옵니다. 실제 파일을 수정하지 않습니다.

**Q15 인덱스:** `transactions(member_id, spent_on)`에 인덱스를 추가했습니다. 회원별 기간 조회(Q03 유형)에 적합한 순서입니다. `q15` 시연의 `EXPLAIN QUERY PLAN`에서는 **시험 환경에서 `SCAN → SEARCH`**로 바뀌었습니다. 하지만 데이터가 10건뿐이라 **실제 속도 개선 배수를 측정한 것은 아닙니다.** 쓰기 시 인덱스 유지 비용과 저장 공간도 필요합니다.

## 6. 선택 학습: 공식 보너스 예제

<p align="center"><img src="docs/readme/90-report.svg" width="100%" alt="월별 지출 및 사용률 예시"></p>

아래 보너스 SQL은 필수 15개와 **별도 파일 [`docs/bonus_queries.sql`](docs/bonus_queries.sql)**에 넣었습니다. 필수 제출물인 `queries.sql`을 변경하지 않았습니다.

```powershell
py docs/demo.py compare
py docs/demo.py report
```

| 별도 SQL | 내용 | 확인 결과 |
|---|---|---|
| B01 | Q08의 LEFT JOIN과 `NOT EXISTS` 비교 | 둘 다 통신비·쇼핑·의료비 |
| B02 | 월별 지출 추이 | 9월 59,000원 / 10월 14,000원 / 11월 70,900원 |
| B03 | 지출 카테고리 TOP 3 | 식비 63,900원 / 교육 59,000원 / 문화생활 14,000원 |
| B04 | 11월 예산 사용률 | 회원01 식비 30,000원 / 300,000원 = **10%** |

B04는 예산이 있지만 거래가 없는 분류도 보여주기 위해 `LEFT JOIN`을 사용합니다. 사용 금액이 없는 경우 0원으로 표시하고, **예산이 0원이면 0으로 나누지 않도록 사용률을 NULL 처리**합니다. 실제 샘플의 예산은 모두 양수입니다.

## 7. 어떤 파일이 무슨 일을 하나요?

| 파일 | 역할 |
|---|---|
| [`schema.sql`](schema.sql) | 테이블 생성과 PK·FK·제약조건 **공식 제출 원본** |
| [`data.sql`](data.sql) | 샘플 데이터 40건 입력 **공식 제출 원본** |
| [`queries.sql`](queries.sql) | Q01~Q15 필수 SQL **공식 제출 원본** |
| [`results/sql-results.txt`](results/sql-results.txt) | 15개 SQL의 재현 가능한 실행 결과 **공식 제출 원본** |
| [`docs/demo.py`](docs/demo.py) | 원본 SQL을 읽어 임시 DB에서 재현하는 **설명·시연 도구** |
| [`docs/bonus_queries.sql`](docs/bonus_queries.sql) | 공식 보너스 과제를 연습하는 **선택 SQL 4개** |
| [`docs/시연_명령어.txt`](docs/시연_명령어.txt) | README와 영상에 대응하는 명령어 복사용 목록 |
| [`docs/media/`](docs/media/) | V5의 **유음·무음 영상** 및 한국어 자막 |
| [`docs/readme/`](docs/readme/) | 관계도, JOIN, 집계, 인덱스 등의 그림 |
| [`B6-1 용돈기입장 DB 구조 안내서.png`](B6-1%20용돈기입장%20DB%20구조%20안내서.png) | 전체 테이블 구조 안내 그림 |

**기본 실행 흐름:** `PowerShell 명령` → `docs/demo.py` → **원본 세 SQL 파일 읽기** → SQLite `:memory:` 생성 → SQL 실행 → `results/sql-results.txt`와 확인값 비교 → 화면 출력.

`docs/demo.py`는 **Python 표준 라이브러리** `sqlite3`(DB 실행), `pathlib.Path`(파일 경로), `re`(Q번호 분리), `sys`(명령어 인수·종료코드)만 사용합니다. 외부 패키지 설치나 백엔드 프레임워크가 필요 없습니다.

### 재현 확인과 오류 확인

```powershell
py docs/demo.py
py docs/demo.py not-a-command
```

첫 명령은 `15/15` 성공, 두 번째는 사용법을 보여주고 **0이 아닌 종료코드**로 종료해야 정상입니다. PowerShell에서 마지막 오류 코드를 확인하려면 `$LASTEXITCODE`를 입력합니다. 잘못된 명령은 데이터를 변경하지 않습니다.

**주요 한계:** 샘플 40건으로 SQL을 학습한 결과물입니다. 실서비스 인증, 기존 B2-1 프로그램 자동 연동, 엄격한 날짜 값 검증, 대용량 성능 최적화는 범위 밖입니다.

---

**기술 요약:** “이 프로젝트는 용돈기입장을 네 개 테이블로 분리하고 FK로 연결한 SQL 실습입니다. 테이블마다 10건을 넣고, 조회·조인·집계·서브쿼리·수정·삭제·인덱스까지 필수 쿼리 15개를 작성했습니다. 독립된 메모리 DB에서 시연하여 원본을 보호하며, 실제 결과 파일과 다시 실행한 결과가 모두 일치하는지 확인합니다.”

<sub>기준 자료: 코디세이 공식 B6-1 미션 PDF, GitHub `beatles12/codyssey-b6-1-sql`의 제출 SQL 및 실행 기록, 사용자가 제공한 Claude V5 해설 영상. 본 README는 원본 SQL의 기능 범위를 넘어서 구현했다고 주장하지 않습니다.</sub>
