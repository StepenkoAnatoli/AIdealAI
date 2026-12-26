---
title: Building real software
subject: 0613/programming
order: 4
levels: [3, 6]
sources: [python-docs, mdn, wikipedia-en]
further_reading: [pro-git, mit-ocw]
---
# Building real software

Writing a program that works once on your own computer is only the start. Real software is used by other people, changed by many developers over years, connected to networks and attacked by people looking for weaknesses. This lesson covers the habits and tools that professional programmers rely on to cope with that: automated testing, systematic debugging, version control with git, reading documentation, basic security, and how the web works, from HTML, CSS and JavaScript in the browser to the HTTP messages that travel between browser and server.

## Testing: proving your code does what you think

A **test** is a small piece of code that runs part of your program with known inputs and checks that the output is what you expect. Unlike checking by hand, automated tests can be re-run in seconds after every change.

There are several levels of testing:

- **Unit tests** check one small piece, such as a single function, on its own.
- **Integration tests** check that several pieces work together, such as your code plus a real database.
- **End-to-end tests** drive the whole application the way a user would, for example by clicking through a web page.

Python includes the `unittest` module; the third-party `pytest` is also popular.

Good tests check the **edge cases**, not just the easy middle: empty inputs, a single item, zero, negative numbers, very large values and exact boundaries. Tests also give you a **regression** safety net: when you fix a bug, add a test that would have caught it, so it can never quietly return. Some developers write the test before the code, a practice called **test-driven development (TDD)**: write a failing test, write just enough code to pass it, then tidy up. Tests cannot prove a program has no bugs, only that the cases you thought of work.

## Debugging: finding out why it is wrong

A **bug** is a fault in a program; **debugging** is the work of finding and fixing it. Good debugging is a scientific method, not guessing:

1. **Reproduce** the problem reliably. Find the smallest input that shows it.
2. **Read the error message** and traceback fully. The last line says what went wrong; the lines above show the chain of calls that led there.
3. **Form a hypothesis** about the cause, such as "the starting value is wrong for negative numbers".
4. **Test the hypothesis** by gathering evidence: print the values of variables at key points, use `assert` statements to check what you believe is true, or step through the code in a **debugger**. Python has a built-in debugger, `pdb`, which you can start by putting `breakpoint()` in your code.
5. **Fix** the cause, not the symptom, and add a test.

When stuck, try two classic tricks. **Rubber duck debugging**: explain your code line by line to someone, or to a toy duck, and the mismatch often shows itself. **Bisection** means halving the search space: if the program worked last week and fails today, check a version from halfway between, and repeat. Git can do this automatically with `git bisect`.

## Version control with git

**Version control** records every change to a project's files, who made it and why. It lets you return to any earlier version and lets several people work on the same code without overwriting each other. The most widely used system today is **git**, created by Linus Torvalds in 2005 to manage the Linux kernel. Services such as GitHub and GitLab host git repositories online, but git itself runs on your own computer.

Key ideas:

- A **repository** (repo) is a project folder whose history git tracks.
- A **commit** is a saved snapshot of the project, with a message describing the change and a unique ID (a hash).
- The **staging area** is where you gather the changes that will go into the next commit, so one commit can contain a single logical change.
- A **branch** is an independent line of work. You might make a branch to build a new feature without disturbing the working main branch.
- **Merging** combines a branch's commits back into another branch. If two branches changed the same lines differently, git reports a **merge conflict** for a person to resolve.
- A **remote** is a copy of the repository somewhere else, such as on GitHub. You **push** your commits to it and **pull** others' commits from it.

A typical day-to-day sequence of commands looks like this (the text after `#` explains each step):

```
git init                     # start tracking this folder
git status                   # what has changed?
git add average.py           # stage a file for the next commit
git commit -m "Handle empty lists in average"   # record a snapshot
git log --oneline            # list past commits
git switch -c empty-input    # create and move to a new branch
git switch main              # go back to the main branch
git merge empty-input        # bring the branch's commits into main
```

In teams, changes are usually proposed as a **pull request** (GitHub's name; GitLab says merge request): a branch that others review before it is merged. Good commit messages say *why* a change was made.

## Reading documentation

No programmer remembers everything; good programmers are good at *finding out*, first in the official **documentation**. It usually has a **tutorial** that teaches step by step, **how-to guides** for specific tasks, and a **reference** that lists every function and its parameters exactly.

When you meet an unfamiliar function, look up its reference entry and check: what arguments it takes and their types, what it returns, what errors it can raise, and any notes about versions. In Python you can also type `help(len)` or read a function's docstring. For the web, MDN Web Docs is the standard reference for HTML, CSS and JavaScript.

Answers found elsewhere online, including from AI assistants, can be outdated or wrong, so test any code you borrow and check its licence.

## Security basics

Any program that accepts input from people, files or the network must assume some of that input is hostile. A few principles prevent most common problems:

- **Never trust input.** Check (validate) that input has the expected form and range before you use it.
- **Keep data and code apart.** Many attacks work by smuggling instructions inside data. In **SQL injection**, text typed into a form is pasted into a database command and changes its meaning. In **cross-site scripting (XSS)**, text containing `<script>` is shown on a web page and runs as code in other users' browsers. The cures are parameterised queries for databases and **escaping** text before putting it into HTML.
- **Store passwords only as slow, salted hashes.** A hash is a one-way scramble. A **salt** is random data added per user so that identical passwords give different hashes. Use a deliberately slow algorithm designed for passwords, such as bcrypt, scrypt, Argon2 or PBKDF2, never plain text and never a fast hash alone.
- **Keep secrets out of code.** API keys and passwords should not be written into source files or committed to git, where they are easy to leak; load them from configuration or environment variables instead.
- **Least privilege.** Give each program and user only the access it needs.
- **Keep dependencies updated** and **use HTTPS** for anything sent across a network.

The OWASP Top Ten, from the Open Worldwide Application Security Project, lists the most common web application risks.

## The web: HTML, CSS, JavaScript and HTTP

The World Wide Web was proposed by Tim Berners-Lee at CERN in 1989. A web page is built from three languages that the browser understands, each with its own job:

- **HTML** (HyperText Markup Language) gives the page its *structure and meaning*: headings, paragraphs, links, images, forms. It is written as nested **elements** marked by tags, such as `<h1>Title</h1>`.
- **CSS** (Cascading Style Sheets) controls the *appearance*: colours, fonts, spacing and layout. A CSS rule has a **selector** that picks elements and **declarations** that style them, such as `h1 { color: darkblue; }`.
- **JavaScript** adds *behaviour*. It runs in the browser and can react to clicks and key presses, change the page through the **DOM** (Document Object Model, the browser's tree of the page's elements), and fetch data from servers. JavaScript also runs outside the browser, for example with Node.js.

Here is a complete small page that uses all three:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Counter</title>
  <style>
    #count { color: darkblue; }
  </style>
</head>
<body>
  <h1>Clicks: <span id="count">0</span></h1>
  <button id="add">Add one</button>
  <script>
    let clicks = 0;
    document.getElementById("add").addEventListener("click", () => {
      clicks += 1;
      document.getElementById("count").textContent = clicks;
    });
  </script>
</body>
</html>
```

Saved as a `.html` file and opened in a browser, it shows a heading and a button; each click adds one to the number. Using `textContent` rather than `innerHTML` is a security habit: it never treats the value as HTML.

Browsers and servers talk using **HTTP** (HyperText Transfer Protocol). It is a request–response protocol: the client sends a **request**, the server sends back a **response**. A request has a **method**, a **path**, **headers** and sometimes a **body**. The main methods are GET (read something), POST (send data, such as a form), PUT or PATCH (update) and DELETE (remove). A response starts with a three-digit **status code**:

| Code range | Meaning | Examples |
|---|---|---|
| 2xx | success | 200 OK, 201 Created |
| 3xx | redirection | 301 Moved Permanently, 304 Not Modified |
| 4xx | the client made an error | 400 Bad Request, 403 Forbidden, 404 Not Found |
| 5xx | the server failed | 500 Internal Server Error, 503 Service Unavailable |

The `Content-Type` header says what kind of data the body holds, such as `text/html` or `application/json`. **JSON** (JavaScript Object Notation) is the most common format for data exchanged between programs on the web; it looks much like Python dictionaries and lists. **HTTPS** is HTTP sent through an encrypted TLS connection, so that others on the network cannot read or alter it. A **URL** such as `https://example.com/api/hello?lang=en` names the scheme (`https`), the host (`example.com`), the path (`/api/hello`) and an optional query (`lang=en`).

## Worked examples

**Example 1: a test finds a bug.** We write a function and three tests, including an edge case, and run them with a tiny loop.

```python
def average(numbers):
    return sum(numbers) / len(numbers)

def test_average_simple():
    assert average([2, 4, 6]) == 4

def test_average_single():
    assert average([5]) == 5

def test_average_empty():
    assert average([]) == 0

for test in [test_average_simple, test_average_single, test_average_empty]:
    try:
        test()
        print("PASS", test.__name__)
    except Exception as err:
        print("FAIL", test.__name__, type(err).__name__)
```

Output:

```
PASS test_average_simple
PASS test_average_single
FAIL test_average_empty ZeroDivisionError
```

The empty list makes `len(numbers)` zero, so the division fails. (Whether the average of nothing should be 0, `None` or an error is a design decision; the test records our choice, 0. The fix is to return 0 when the list is empty.)

**Example 2: debugging a logic error.**

```python
def largest(numbers):
    best = 0
    for n in numbers:
        if n > best:
            best = n
    return best

print(largest([3, 9, 4]))
print(largest([-5, -2, -8]))

def largest_fixed(numbers):
    best = numbers[0]            # start from a real item, not a guess
    for n in numbers[1:]:
        if n > best:
            best = n
    return best

print(largest_fixed([-5, -2, -8]))
```

Output:

```
9
0
-2
```

There is no error message, only a wrong answer: 0 is not even in the list. Hypothesis: the starting value 0 beats every negative number, so `best` never changes. Fix: start from the first item.

**Example 3: SQL injection and the cure.** Python's built-in `sqlite3`, with an in-memory database.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE users (name TEXT, secret TEXT)")
db.executemany("INSERT INTO users VALUES (?, ?)",
               [("alice", "a1"), ("bob", "b2")])

attack = "nobody' OR '1'='1"

# Unsafe: user input pasted straight into the SQL text.
unsafe_sql = f"SELECT name FROM users WHERE name = '{attack}'"
print(unsafe_sql)
print("unsafe:", db.execute(unsafe_sql).fetchall())

# Safe: a parameterised query keeps the input as data, never as SQL.
safe = db.execute("SELECT name FROM users WHERE name = ?", (attack,))
print("safe:", safe.fetchall())
```

Output:

```
SELECT name FROM users WHERE name = 'nobody' OR '1'='1'
unsafe: [('alice',), ('bob',)]
safe: []
```

The quote mark closes the string early and `OR '1'='1'` is always true, so every user is returned. With the `?` placeholder, the whole input is treated as one name, and nobody has that name.

**Example 4: escaping text for HTML (JavaScript, run with Node.js).**

```javascript
function escapeHtml(text) {
  return text
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

const comment = '<script>alert("hi")</script>';
console.log("raw:     " + comment);
console.log("escaped: " + escapeHtml(comment));
```

Output:

```
raw:     <script>alert("hi")</script>
escaped: &lt;script&gt;alert(&quot;hi&quot;)&lt;/script&gt;
```

After escaping, a browser shows the comment as harmless text instead of running it. `&` must be replaced first, or the `&` in the other replacements would be escaped twice. In practice, use your framework's built-in escaping.

**Example 5: a web server and client in one program.** A tiny HTTP server on your own computer (`127.0.0.1`), plus a client that requests pages from it.

```python
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import urlopen
from urllib.error import HTTPError

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/hello":
            body = json.dumps({"message": "hello", "path": self.path}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
        else:
            body = b"not found"
            self.send_response(404)
            self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass  # keep the example's output quiet

server = HTTPServer(("127.0.0.1", 0), Handler)   # port 0: pick any free port
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}"

with urlopen(base + "/api/hello") as response:
    print(response.status, response.headers["Content-Type"])
    print(json.loads(response.read()))

try:
    urlopen(base + "/missing")
except HTTPError as err:
    print(err.code, err.read().decode())
server.shutdown()
```

Output:

```
200 application/json
{'message': 'hello', 'path': '/api/hello'}
404 not found
```

The server answers a GET for `/api/hello` with status 200 and a JSON body, and anything else with 404. Every website follows this request–response pattern. The built-in `http.server` is for learning and testing, not for public sites.

## Common mistakes

- Testing only the "happy path" and never the empty, zero, negative or boundary cases.
- Changing code at random until the error goes away, instead of forming and testing a hypothesis.
- Committing passwords, API keys or other secrets to a repository; even if deleted later, they stay in the history.
- Building SQL commands or HTML by pasting user input into strings.
- Storing passwords in plain text, or with a fast hash and no salt.
- Thinking a 404 means the server is broken; 4xx codes mean the request was wrong, 5xx codes mean the server failed.

## Key terms

- **unit test**: an automated check of one small piece of code on its own.
- **edge case**: an input at the extreme or boundary of what is allowed.
- **version control**: a system that records the history of changes to files.
- **commit**: a saved snapshot in a git repository, with a message and an ID.
- **branch**: an independent line of development in a repository.
- **merge conflict**: when two branches change the same lines differently and a person must choose.
- **SQL injection**: an attack where input changes the meaning of a database command.
- **cross-site scripting (XSS)**: an attack where input is shown on a page and runs as script.
- **salt**: random data added to a password before hashing so that equal passwords give different hashes.
- **HTML / CSS / JavaScript**: the languages for a web page's structure, appearance and behaviour.
- **DOM**: the browser's tree of a page's elements, which JavaScript can read and change.
- **HTTP**: the request–response protocol between web clients and servers.
- **status code**: the three-digit number at the start of an HTTP response.
- **JSON**: a text format for structured data, widely used by web APIs.

## Check yourself

1. Why are automated tests better than checking by hand after every change?
Answer: they are fast, repeatable and check everything every time, so a change that breaks an old feature is noticed at once.

2. Name three edge cases worth testing for a function that finds the largest number in a list.
Answer: for example an empty list, a list with one item, and a list of only negative numbers (also: equal values, very large numbers).

3. What is the difference between a commit and a branch in git?
Answer: a commit is one saved snapshot of the project; a branch is a line of work made of a series of commits that can grow independently.

4. A web server answers with status 503. Whose problem is it likely to be, the client's or the server's?
Answer: the server's; 5xx codes mean the server failed (503 means it is unavailable, for example overloaded or down for maintenance).

5. Why does a parameterised query stop SQL injection?
Answer: the input is sent to the database separately from the command, as data only, so quote marks or SQL words in it cannot change the command's meaning.

6. Why add a random salt to each password before hashing?
Answer: so that users with the same password get different hashes and an attacker cannot use one precomputed table to crack many passwords at once.

7. Which of HTML, CSS and JavaScript would you change to make all headings green, and which to make a button show a message when clicked?
Answer: CSS for the colour; JavaScript for the click behaviour.

## Sources and further reading
- [Python documentation](https://docs.python.org/3/): the `unittest`, `pdb`, `sqlite3`, `hashlib` and `http.server` module pages.
- [Scott Chacon and Ben Straub, Pro Git](https://git-scm.com/book/en/v2): chapters 1 to 3 on getting started, git basics and branching.
- [MDN Web Docs](https://developer.mozilla.org): the "Learn web development" guides to HTML, CSS and JavaScript, and the HTTP reference for methods, headers and status codes.
- [MIT OpenCourseWare](https://ocw.mit.edu): software construction and computer systems security courses.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Software testing", "Git", "SQL injection", "Cross-site scripting" and "HTTP".
