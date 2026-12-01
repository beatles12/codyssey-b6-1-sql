-- 보너스 학습용 SQL: 공식 필수 Q01~Q15와 별개이며 원본 파일을 수정하지 않습니다.
-- B01. Q08과 같은 질문을 NOT EXISTS 서브쿼리로 풀기
SELECT c.id, c.name
FROM categories AS c
WHERE NOT EXISTS (
    SELECT 1 FROM transactions AS t WHERE t.category_id = c.id
);

-- B02. 월별 지출 추이 (SQLite substr로 YYYY-MM 추출)
SELECT substr(t.spent_on, 1, 7) AS month, SUM(t.amount) AS total_expense
FROM transactions AS t
JOIN categories AS c ON t.category_id = c.id
WHERE c.type = 'expense'
GROUP BY substr(t.spent_on, 1, 7)
ORDER BY month;

-- B03. 지출 카테고리 상위 3개 (기간 전체 합계)
SELECT c.name, SUM(t.amount) AS total_expense
FROM transactions AS t
JOIN categories AS c ON t.category_id = c.id
WHERE c.type = 'expense'
GROUP BY c.id, c.name
ORDER BY total_expense DESC
LIMIT 3;

-- B04. 2026년 11월 월별 예산 사용률 (거래 없는 예산도 표시)
SELECT m.name, c.name, b.limit_amount,
       COALESCE(SUM(t.amount), 0) AS spent,
       CASE WHEN b.limit_amount = 0 THEN NULL
            ELSE ROUND(COALESCE(SUM(t.amount), 0) * 100.0 / b.limit_amount, 1)
       END AS usage_percent
FROM budgets AS b
JOIN members AS m ON b.member_id = m.id
JOIN categories AS c ON b.category_id = c.id
LEFT JOIN transactions AS t ON t.member_id = b.member_id
    AND t.category_id = b.category_id AND substr(t.spent_on, 1, 7) = b.month
WHERE b.month = '2026-11'
GROUP BY b.id
ORDER BY usage_percent DESC, b.id;
