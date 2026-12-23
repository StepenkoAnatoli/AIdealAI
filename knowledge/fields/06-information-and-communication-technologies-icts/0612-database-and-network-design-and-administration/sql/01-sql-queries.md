---
title: SQL queries
subject: 0612/sql
order: 1
levels: [3, 6]
sources: [wikibooks, python-docs, wikipedia-en]
further_reading: [mit-ocw]
---
# SQL queries

SQL (Structured Query Language) is the standard language for asking questions of relational databases and for changing their data. Banks, shops, hospitals and phone apps all keep data in tables read and written with SQL. This lesson builds up the main kinds of query: choosing and sorting rows, combining tables with JOIN, summarising with GROUP BY, nesting queries, and changing data. It ends with indexes, which make queries fast, and transactions, which keep data correct. Every query and result shown was run with SQLite through Python's built-in `sqlite3` module, so you can try them yourself.

## Tables, rows and columns

A **relational database** stores data in **tables**, like spreadsheets with strict rules: every **row** describes one thing (one student, one order), and every **column** holds one kind of fact about it, with a **type** such as INTEGER, TEXT or REAL.

Most tables have a **primary key**: a column (or set of columns) whose value is different in every row, so each row can be named exactly. A **foreign key** is a column that holds the primary key of a row in another table, which is how tables refer to each other.

All examples in this lesson use three small tables about a college:

```sql
CREATE TABLE students (
  id    INTEGER PRIMARY KEY,
  name  TEXT NOT NULL,
  year  INTEGER
);
CREATE TABLE courses (
  id      INTEGER PRIMARY KEY,
  title   TEXT NOT NULL,
  credits INTEGER
);
CREATE TABLE enrolments (
  student_id INTEGER REFERENCES students(id),
  course_id  INTEGER REFERENCES courses(id),
  grade      INTEGER,
  PRIMARY KEY (student_id, course_id)
);
INSERT INTO students VALUES (1,'Ada',2),(2,'Bilal',1),(3,'Chen',2),(4,'Dina',3),(5,'Emil',1);
INSERT INTO courses VALUES (10,'Databases',6),(11,'Networks',6),(12,'Statistics',4);
INSERT INTO enrolments VALUES (1,10,88),(1,11,74),(2,10,65),(3,10,91),(3,12,70),(4,11,58),(4,12,NULL);
```

`NOT NULL` means the column must always have a value. `REFERENCES` declares a foreign key: every `student_id` in `enrolments` must be a real student's `id`. The pair (student_id, course_id) is a **composite** primary key: a student enrols in a given course only once. Dina has no grade in Statistics yet, so that cell holds **NULL**, SQL's marker for "unknown or missing". Emil is not enrolled in anything.

SQL is **declarative**: you describe *what* result you want, and the database decides *how* to compute it. Keywords are not case-sensitive, but capitals make queries easier to read.

## Choosing rows: SELECT, WHERE and ORDER BY

The basic query has the shape `SELECT columns FROM table WHERE condition ORDER BY columns`. Only SELECT and FROM are required.

```sql
SELECT name, year FROM students WHERE year = 2 ORDER BY name;
```

| name | year |
|---|---|
| Ada | 2 |
| Chen | 2 |

`SELECT *` means "all columns". WHERE keeps only rows for which the condition is true, using `=`, `<>` (not equal; many databases also accept `!=`), `<`, `>`, `<=`, `>=`, and can be combined with `AND`, `OR` and `NOT`. Other useful tests are `BETWEEN 60 AND 80`, `IN (10, 12)`, and `LIKE 'Da%'`, where `%` matches any run of characters and `_` matches exactly one.

ORDER BY sorts the result. Add `DESC` for descending order, and list several columns to break ties: `ORDER BY credits DESC, title` puts the 6-credit courses first, alphabetically, then Statistics. Without ORDER BY, rows may come back in any order. `LIMIT 3` (in SQLite, PostgreSQL and MySQL) returns only the first three rows, which together with ORDER BY answers "top three" questions.

**NULL needs care.** NULL is not a value that equals anything, not even another NULL. The comparison `year = NULL` is never true, so `WHERE year = NULL` returns no rows at all. To test for missing values you must write `IS NULL` or `IS NOT NULL`. This is one of the most common beginner mistakes.

## Combining tables with JOIN

The `enrolments` table holds only numbers. To see names and titles we must **join** it with the other two tables, matching rows whose keys agree:

```sql
SELECT s.name, c.title, e.grade
FROM enrolments e
JOIN students s ON s.id = e.student_id
JOIN courses  c ON c.id = e.course_id
ORDER BY s.name, c.title;
```

| name | title | grade |
|---|---|---|
| Ada | Databases | 88 |
| Ada | Networks | 74 |
| Bilal | Databases | 65 |
| Chen | Databases | 91 |
| Chen | Statistics | 70 |
| Dina | Networks | 58 |
| Dina | Statistics | NULL |

`e`, `s` and `c` are **aliases**, short names for the tables, and ON gives the matching rule. A plain JOIN (**INNER JOIN**) keeps only matching combinations, so Emil, who has no enrolments, does not appear.

A **LEFT JOIN** keeps every row of the left-hand table even when nothing matches on the right, filling the missing columns with NULL:

```sql
SELECT s.name, e.course_id
FROM students s
LEFT JOIN enrolments e ON e.student_id = s.id
ORDER BY s.name;
```

| name | course_id |
|---|---|
| Ada | 10 |
| Ada | 11 |
| Bilal | 10 |
| Chen | 10 |
| Chen | 12 |
| Dina | 11 |
| Dina | 12 |
| Emil | NULL |

Emil now appears, with NULL for the course. LEFT JOIN is how you answer questions like "which customers have never ordered?". There is also RIGHT JOIN (the mirror image) and FULL OUTER JOIN (keep unmatched rows from both sides). Forgetting the ON condition produces a **cross join**, where every row is paired with every other row: 5 students and 7 enrolments would give 35 mostly meaningless rows.

## Summarising with GROUP BY and HAVING

**Aggregate functions** turn many rows into one value: `COUNT`, `SUM`, `AVG`, `MIN` and `MAX`. With **GROUP BY**, the database first splits the rows into groups that share a value, then computes the aggregates once per group:

```sql
SELECT c.title,
       COUNT(*)               AS enrolled,
       COUNT(e.grade)         AS graded,
       ROUND(AVG(e.grade), 1) AS avg_grade
FROM enrolments e
JOIN courses c ON c.id = e.course_id
GROUP BY c.title
ORDER BY c.title;
```

| title | enrolled | graded | avg_grade |
|---|---|---|---|
| Databases | 3 | 3 | 81.3 |
| Networks | 2 | 2 | 66.0 |
| Statistics | 2 | 1 | 70.0 |

Check Databases by hand: (88 + 65 + 91) / 3 = 244 / 3 = 81.33..., rounded to 81.3. Look closely at Statistics. `COUNT(*)` counts rows, so it gives 2, but `COUNT(e.grade)` counts only non-NULL grades, so it gives 1. `AVG` also ignores NULLs, so the average is 70 / 1 = 70.0, not 70 / 2. Whether that is what you want depends on the question, which is why you must know how NULL behaves.

WHERE filters rows *before* grouping; **HAVING** filters groups *after* grouping, so it can test an aggregate:

```sql
SELECT c.title, COUNT(*) AS students
FROM enrolments e JOIN courses c ON c.id = e.course_id
GROUP BY c.title
HAVING COUNT(*) >= 3;
```

| title | students |
|---|---|
| Databases | 3 |

A query is evaluated logically in this order: FROM and JOIN, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT. That is why an aggregate cannot appear in WHERE: the groups do not exist yet.

## Subqueries

A **subquery** is a query inside another query, in brackets. A subquery that returns a single value can be used wherever a value can. This finds the students who beat the Databases average:

```sql
SELECT s.name, e.grade
FROM enrolments e JOIN students s ON s.id = e.student_id
WHERE e.course_id = 10
  AND e.grade > (SELECT AVG(grade) FROM enrolments WHERE course_id = 10);
```

| name | grade |
|---|---|
| Ada | 88 |
| Chen | 91 |

The inner query computes 81.33..., and only 88 and 91 are above it. A subquery that returns a column of values can be used with IN or NOT IN:

```sql
SELECT name FROM students
WHERE id NOT IN (SELECT student_id FROM enrolments);
```

| name |
|---|
| Emil |

One warning: if the subquery's column can contain NULL, `NOT IN` returns no rows at all, because "x is not in a list containing an unknown" can never be shown true; `NOT EXISTS` avoids that trap. Many queries can be written either with a join or a subquery; pick whichever is clearer.

## Changing data: INSERT, UPDATE and DELETE

Three statements change data. Starting again from the original tables:

```sql
INSERT INTO students (name, year) VALUES ('Farah', 1);
UPDATE enrolments SET grade = 62 WHERE student_id = 4 AND course_id = 12;
DELETE FROM enrolments WHERE grade < 60;
```

Each one affects exactly one row here. Farah gets the next free id automatically (6), because in SQLite an `INTEGER PRIMARY KEY` column is filled in for you when you leave it out. Dina's Statistics grade becomes 62. The DELETE removes Dina's Networks enrolment, the only grade below 60. Afterwards the enrolments are:

| student_id | course_id | grade |
|---|---|---|
| 1 | 10 | 88 |
| 1 | 11 | 74 |
| 2 | 10 | 65 |
| 3 | 10 | 91 |
| 3 | 12 | 70 |
| 4 | 12 | 62 |

**UPDATE and DELETE without WHERE change every row in the table.** `DELETE FROM enrolments;` empties it. A safe habit is to run the same WHERE clause in a SELECT first, check the rows it picks, and only then change them.

A program must never glue user input into SQL text: input containing quote marks could change the query's meaning, an attack called **SQL injection**. Instead use **parameters**, placeholders the database fills in strictly as data. In Python's `sqlite3`: `con.execute("SELECT * FROM students WHERE name = ?", (name,))`.

## Indexes and transactions

**Indexes.** To find `WHERE name = 'Chen'` in a table with no help, the database must read every row, a **full table scan** that costs O(n). An **index** is a separate, sorted structure (usually a B-tree) that maps column values to rows, so a lookup takes about O(log n) steps, the same idea as the index at the back of a book. You create one with `CREATE INDEX idx_students_name ON students(name);`. Primary keys are indexed automatically.

Indexes are not free: each takes storage, and every INSERT, UPDATE and DELETE must update every index on the table. So you index the columns you often search, join or sort on. In SQLite, `EXPLAIN QUERY PLAN` shows whether a query uses an index: before the index above, a lookup by name reports `SCAN students` (read every row); afterwards it reports `SEARCH students USING INDEX idx_students_name (name=?)`.

**Transactions.** Many changes only make sense together: moving money means subtracting from one account and adding to another, and a crash in between would make money vanish or appear. A **transaction** groups statements into one unit: `BEGIN`, the statements, then `COMMIT` to make them all permanent, or `ROLLBACK` to undo them all. The guarantees a transaction gives are summed up as **ACID**: atomicity (all or nothing), consistency (rules such as constraints still hold), isolation (concurrent transactions do not see each other's half-finished work) and durability (once committed, changes survive a crash). The next lesson, on database design, looks at ACID more closely.

## Worked examples

**Example 1: a grade report from three tables.** Question: for each student who has at least one grade, show their number of graded courses and their average grade, best average first.

Steps: join students to enrolments; drop ungraded rows with WHERE, before grouping; group by student; sort.

```sql
SELECT s.name, COUNT(*) AS graded, ROUND(AVG(e.grade), 1) AS average
FROM students s
JOIN enrolments e ON e.student_id = s.id
WHERE e.grade IS NOT NULL
GROUP BY s.id, s.name
ORDER BY average DESC;
```

On the original data this gives:

| name | graded | average |
|---|---|---|
| Ada | 2 | 81.0 |
| Chen | 2 | 80.5 |
| Bilal | 1 | 65.0 |
| Dina | 1 | 58.0 |

Check by hand: Ada (88 + 74) / 2 = 81; Chen (91 + 70) / 2 = 80.5; Bilal 65; Dina has only one non-NULL grade, 58. Emil has no enrolments, so the inner join drops him. Grouping by `s.id` as well as `s.name` keeps two different students who share a name apart.

**Example 2: a transaction that rolls back.** This Python program moves money between accounts. The table has a CHECK constraint forbidding negative balances. The `with con:` block runs both updates as one transaction: it commits if both succeed and rolls back if either fails.

```python
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("""CREATE TABLE accounts (
    name    TEXT PRIMARY KEY,
    balance INTEGER NOT NULL CHECK (balance >= 0))""")
con.execute("INSERT INTO accounts VALUES ('Ada', 100), ('Bilal', 20)")
con.commit()

def transfer(src, dst, amount):
    try:
        with con:  # one transaction: commit on success, roll back on error
            con.execute("UPDATE accounts SET balance = balance + ? WHERE name = ?",
                        (amount, dst))
            con.execute("UPDATE accounts SET balance = balance - ? WHERE name = ?",
                        (amount, src))
        print("transfer of", amount, "committed")
    except sqlite3.IntegrityError as err:
        print("transfer of", amount, "rolled back:", err)
    print(con.execute("SELECT name, balance FROM accounts ORDER BY name").fetchall())

transfer("Ada", "Bilal", 30)
transfer("Ada", "Bilal", 500)
```

Output:

```
transfer of 30 committed
[('Ada', 70), ('Bilal', 50)]
transfer of 500 rolled back: CHECK constraint failed: balance >= 0
[('Ada', 70), ('Bilal', 50)]
```

In the second transfer, Bilal is credited 500 first; then taking 500 from Ada would leave −430, which breaks the constraint. Because both updates are in one transaction, the credit to Bilal is undone too, and the balances stay at 70 and 50. Without the transaction, Bilal would have kept 500 that came from nowhere. Note also the `?` parameters, used for every value.

## Common mistakes

- Writing `= NULL` or `<> NULL` instead of `IS NULL` or `IS NOT NULL`; such comparisons are never true.
- Running UPDATE or DELETE without a WHERE clause, or with the wrong one. Test the WHERE with a SELECT first.
- Forgetting the ON condition in a join and getting a huge cross join.
- Using an inner join when rows with no match must be kept; use LEFT JOIN.
- Putting an aggregate test such as `COUNT(*) > 2` in WHERE instead of HAVING.
- Selecting a column that is neither grouped nor aggregated; many databases reject it, and others return a value from an arbitrary row.
- Assuming rows come back in a fixed order without ORDER BY.
- Building queries by joining strings with user input instead of using parameters.

## Key terms

- **Primary key**: a column or set of columns whose value identifies each row uniquely.
- **Foreign key**: a column holding another table's primary key, linking the two tables.
- **NULL**: the marker for a missing or unknown value; it is not equal to anything, including itself.
- **JOIN**: combining rows of two tables that satisfy a matching condition; INNER keeps only matches, LEFT keeps all left-hand rows.
- **Aggregate function**: a function such as COUNT, SUM or AVG that turns many rows into one value.
- **GROUP BY / HAVING**: split rows into groups and compute aggregates per group / filter whole groups.
- **Index**: an extra sorted structure that speeds up searches on a column at some cost to writes.
- **Transaction**: a group of statements that succeed or fail as a unit, ended by COMMIT or ROLLBACK.
- **Parameterised query**: a query with placeholders filled in as data, which prevents SQL injection.

## Check yourself

1. Write a query that lists the titles of all courses worth 6 credits, in alphabetical order.
Answer: `SELECT title FROM courses WHERE credits = 6 ORDER BY title;` which returns Databases, then Networks.

2. Why does `SELECT name FROM students WHERE year = NULL;` return nothing even if some years are missing?
Answer: comparing anything with NULL using `=` gives "unknown", never true, so no row passes; the test must be `year IS NULL`.

3. In the original data, what do `COUNT(*)` and `COUNT(grade)` return for the whole enrolments table?
Answer: 7 and 6. There are 7 rows, but one grade (Dina, Statistics) is NULL, and COUNT of a column skips NULLs.

4. What is the difference between WHERE and HAVING?
Answer: WHERE filters individual rows before they are grouped; HAVING filters groups after grouping and can therefore test aggregates.

5. You want every student listed with the number of courses they take, including students who take none (shown as 0). Which kind of join do you need, and what should you count?
Answer: a LEFT JOIN from students to enrolments, counting a column from enrolments such as `COUNT(e.course_id)`, which gives 0 for Emil; `COUNT(*)` would wrongly give 1, since his row still exists.

6. Give one benefit and one cost of adding an index.
Answer: lookups, joins and sorts on that column become much faster (about O(log n) instead of a full scan); but the index uses storage and slows down every insert, update and delete.

7. In Example 2, why does Bilal's balance stay at 50 after the failed transfer, even though the update that credited him succeeded?
Answer: both updates were in the same transaction; when the second failed, the whole transaction was rolled back, undoing the first update as well (atomicity).

## Sources and further reading
- [Wikibooks](https://en.wikibooks.org): the book "Structured Query Language" for a fuller tour of SQL statements, joins and grouping.
- [Python documentation](https://docs.python.org/3/): the `sqlite3` module page, including how to use placeholders and how transactions are handled.
- [MIT OpenCourseWare](https://ocw.mit.edu): database systems course materials on relational queries, indexing and transactions.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "SQL", "Join (SQL)", "Null (SQL)", "Database index" and "SQL injection".
