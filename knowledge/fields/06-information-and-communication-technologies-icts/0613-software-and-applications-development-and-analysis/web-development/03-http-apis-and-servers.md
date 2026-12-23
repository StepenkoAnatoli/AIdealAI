---
title: HTTP, APIs and servers
subject: 0613/web-development
order: 3
levels: [3, 6]
sources: [mdn, wikipedia-en, wikibooks, python-docs]
further_reading: [mit-ocw]
---
# HTTP, APIs and servers

A web page in a browser is only half of a web application. The other half runs on a **server**: a program on another computer that stores data, checks who is allowed to do what, and answers requests. The two halves talk using HTTP. This lesson looks at HTTP in more depth (methods, status codes, headers), at how servers offer data to other programs as REST APIs using JSON, and at a small working server written for Node.js. It then explains how a server remembers who you are with cookies and sessions, why browsers restrict requests between websites (the same-origin policy and CORS), and the three classic web attacks every developer must defend against: cross-site scripting (XSS), cross-site request forgery (CSRF) and SQL injection.

## HTTP requests and responses

HTTP (HyperText Transfer Protocol) is a **request–response** protocol. The client, usually a browser or another program, opens a connection to the server and sends a request; the server sends back exactly one response. In HTTP/1.1 the messages are plain text, so you can read one directly:

```
POST /notes HTTP/1.1
Host: api.example.com
Content-Type: application/json
Content-Length: 19

{"text":"Buy milk"}
```

```
HTTP/1.1 201 Created
Content-Type: application/json
Location: /notes/1

{"id":1,"text":"Buy milk"}
```

A request has a **method**, a **target** (the path and optional query string), **headers** (name–value lines carrying extra information) and an optional **body**. A response has a **status code** and reason phrase, headers and an optional body. A blank line separates headers from body.

HTTP itself is **stateless**: each request stands alone, and the server is not required to remember anything between them. Everything that feels like memory, such as being logged in, is built on top, usually with cookies.

HTTP/2 (2015) and HTTP/3 (2022) change how messages travel, in binary and with many requests sharing a connection, but keep the same methods, headers and status codes. **HTTPS** is HTTP inside an encrypted TLS connection, now the normal way to serve any site.

## Methods and status codes

The **method** says what the client wants to do with the resource named by the path.

| Method | Purpose | Safe? | Idempotent? |
|---|---|---|---|
| GET | read a resource | yes | yes |
| HEAD | like GET, but headers only | yes | yes |
| POST | create something, or run an action | no | no |
| PUT | replace a resource with the body sent | no | yes |
| PATCH | change part of a resource | no | not necessarily |
| DELETE | remove a resource | no | yes |
| OPTIONS | ask which methods are allowed | yes | yes |

**Safe** means the request should not change anything on the server, so crawlers and caches may send it freely. **Idempotent** means that sending it twice has the same effect as sending it once: deleting note 7 twice still leaves it deleted, but posting "Buy milk" twice may create two notes. When a network fails and a client does not know whether its request arrived, idempotent requests can simply be retried.

The **status code** is three digits whose first digit gives the class: 1xx informational, 2xx success, 3xx redirection, 4xx client error, 5xx server error. The ones you will use most in an API:

| Code | Name | Typical use |
|---|---|---|
| 200 | OK | a successful GET, PUT or PATCH with a body |
| 201 | Created | POST created a resource; a `Location` header gives its URL |
| 204 | No Content | success with no body, often for DELETE |
| 301 | Moved Permanently | redirect to another URL |
| 400 | Bad Request | the request is malformed, such as invalid JSON |
| 401 | Unauthorized | not logged in (despite its name, it means "not authenticated") |
| 403 | Forbidden | logged in, but not allowed to do this |
| 404 | Not Found | no such resource |
| 405 | Method Not Allowed | the resource exists but not with this method |
| 429 | Too Many Requests | the client is sending too fast (rate limiting) |
| 500 | Internal Server Error | the server's code failed |
| 503 | Service Unavailable | the server is overloaded or down for maintenance |

Accurate codes let clients react without reading the body: a 401 can open a login page, a 429 can make a client wait and retry.

## REST APIs and JSON

An **API** (application programming interface) is a defined way for one program to use another; a **web API** offers this over HTTP.

Many web APIs follow the **REST** style (Representational State Transfer), described by Roy Fielding in his doctoral dissertation in 2000. In everyday practice, "RESTful" means:

- Data is organised as **resources**, each with a URL: `/notes` is the collection, `/notes/2` is one note.
- The **HTTP methods** say what to do: `GET /notes` lists, `POST /notes` creates, `GET /notes/2` reads one, `PUT /notes/2` replaces it, `DELETE /notes/2` removes it. URLs are nouns; the method is the verb. Prefer `DELETE /notes/2` to `POST /deleteNote?id=2`.
- Each request carries everything needed to handle it, so many identical server copies can share the work.

Resources are usually sent as **JSON** (JavaScript Object Notation, defined in RFC 8259): objects in braces, arrays in brackets, strings in double quotes, numbers, `true`, `false` and `null`, labelled with `Content-Type: application/json`. Good APIs also return errors as JSON with a clear message, carry a version (such as `/v1/notes`) so old clients keep working, and **paginate** long lists (`/notes?page=2&limit=50`). Worked example 1 builds a small REST API.

## Writing a server

A server is a long-running program that listens on a network **port** (80 for HTTP and 443 for HTTPS by default) and calls your code for each request. Node.js includes an `http` module whose core is a function receiving a request object (`req`, with `method`, `url` and `headers`) and a response object (`res`, on which you set the status and headers and write the body). Real projects add a **framework** (such as Express for Node.js, or Flask and Django for Python) for routing and error handling, and a **database**. A server must **validate** every input on its own side, because the client may be any program, not your own polite web page.

## Cookies and sessions

Because HTTP is stateless, a server needs a way to recognise a returning browser. The standard tool is the **cookie**. The server sends a `Set-Cookie` header with a name and value; the browser stores it and sends it back in a `Cookie` header on later requests to that site.

The usual login design is a **session**:

1. The user sends a username and password (over HTTPS).
2. The server checks them, creates a long random **session ID**, stores "this ID belongs to user ada" on the server, and sends the ID in a cookie.
3. Each later request carries the cookie, and the server looks the ID up.
4. Logging out deletes the session on the server.

Anyone who has the session ID is logged in as that user, so it must be long and random. Cookie **attributes** add protection:

| Attribute | Effect |
|---|---|
| `HttpOnly` | page JavaScript cannot read the cookie, so an XSS bug cannot steal it |
| `Secure` | the cookie is only sent over HTTPS |
| `SameSite=Lax` or `Strict` | the cookie is not sent on most requests started by other sites |
| `Max-Age` / `Expires` | when the cookie should be deleted |
| `Path`, `Domain` | which URLs the cookie is sent to |

APIs used by phone apps often send a signed **token** in an `Authorization` header instead.

## The same-origin policy and CORS

An **origin** is the combination of scheme, host and port: `https://app.example.com:443`. Change any one of them and it is a different origin. Browsers enforce the **same-origin policy**: JavaScript running on a page from one origin cannot read responses from another origin. Without it, any website you visited could quietly use your logged-in cookies to read your email from another tab.

Sometimes cross-origin access is wanted, for example when a site's front end at `app.example.com` calls its own API at `api.example.com`. **CORS** (Cross-Origin Resource Sharing) lets a server say which other origins may read its responses. The server replies with an `Access-Control-Allow-Origin` header naming an allowed origin. For requests that could have side effects, such as a PUT or a POST with a JSON body, the browser first sends a **preflight** request with method OPTIONS, asking whether the real request is allowed, and sends the real one only if the answer says yes.

CORS is enforced by browsers: a command-line script ignores it, so it cannot keep data secret from other programs. And CORS relaxes a protection, never adds one; allowing every origin with credentials can expose users' data to any site.

## Web security: XSS, CSRF and SQL injection

These three attacks, all covered by the OWASP Top Ten list of web risks, share a root cause: untrusted data is treated as code or as an instruction.

**Cross-site scripting (XSS).** An attacker's text, such as a comment containing `<script>`, is inserted into a page as HTML, so it runs in every visitor's browser and can act as them. Defences:

- **Escape output** for its context: in HTML, turn `<` into `&lt;` and so on. Template systems and frameworks escape by default; beware the features that switch it off.
- In browser code, use `textContent`, not `innerHTML`, for untrusted text.
- Set cookies `HttpOnly`, and add a **Content Security Policy** header that limits which scripts may run.

**Cross-site request forgery (CSRF).** You are logged in to your bank. A malicious page in another tab holds a hidden form that posts to the bank's "transfer" URL, and your browser attaches the bank's cookie automatically, so the request looks genuine. Defences:

- Set session cookies with `SameSite=Lax` or `Strict`, so the browser does not attach them to most cross-site requests.
- Require a **CSRF token**: a secret random value the server gives the real page and expects back with every state-changing request, in a form field or header. The attacker's page cannot read it, thanks to the same-origin policy. Worked example 2 does this.
- Never change data in response to GET.

**SQL injection.** A server builds a database command by pasting user input into a string, such as `"SELECT * FROM users WHERE name = '" + name + "'"`. An input such as `x' OR '1'='1` closes the quotes early and changes the command's meaning. The defence is **parameterised queries** (also called prepared statements): the command is sent with placeholders, such as `SELECT * FROM users WHERE name = ?`, and the values are sent separately as data, so they can never become SQL. The programming lesson "Building real software" shows this with Python's `sqlite3`.

## Worked examples

All three examples are complete programs for Node.js 18 or later, saved with the `.mjs` extension so that top-level `await` works. Each starts a server on the local machine (port 0 asks the operating system for any free port), uses `fetch` as the client, prints what happens and stops.

**Example 1: a REST API for notes.** The server keeps notes in memory, follows the URL and method conventions from this lesson, and returns proper status codes. The client sends a series of requests and prints each status and body.

```javascript
import http from "node:http";

// In-memory "database". A real API would use a database server.
const notes = new Map();
let nextId = 1;

function send(res, status, data) {
  if (data === undefined) {               // 204 No Content has no body
    res.writeHead(status);
    return res.end();
  }
  res.writeHead(status, { "Content-Type": "application/json" });
  res.end(JSON.stringify(data));
}

async function readText(req) {
  let body = "";
  for await (const chunk of req) body += chunk;
  const { text } = JSON.parse(body);      // throws on bad JSON
  return typeof text === "string" && text !== "" ? text : null;
}

const server = http.createServer(async (req, res) => {
  const match = req.url.match(/^\/notes(?:\/(\d+))?$/);
  if (!match) return send(res, 404, { error: "no such resource" });
  const id = match[1] && Number(match[1]);

  try {
    if (!id && req.method === "GET") return send(res, 200, [...notes.values()]);
    if (!id && req.method === "POST") {
      const text = await readText(req);
      if (!text) return send(res, 400, { error: "text is required" });
      const note = { id: nextId++, text };
      notes.set(note.id, note);
      res.setHeader("Location", `/notes/${note.id}`);
      return send(res, 201, note);
    }
    if (id && !notes.has(id)) return send(res, 404, { error: "note not found" });
    if (id && req.method === "GET") return send(res, 200, notes.get(id));
    if (id && req.method === "PUT") {
      const text = await readText(req);
      if (!text) return send(res, 400, { error: "text is required" });
      notes.set(id, { id, text });
      return send(res, 200, notes.get(id));
    }
    if (id && req.method === "DELETE") {
      notes.delete(id);
      return send(res, 204);
    }
    res.setHeader("Allow", id ? "GET, PUT, DELETE" : "GET, POST");
    return send(res, 405, { error: "method not allowed" });
  } catch {
    return send(res, 400, { error: "invalid JSON" });
  }
});

await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
const base = `http://127.0.0.1:${server.address().port}`;

// A client that prints each request and its response.
async function call(method, path, body) {
  const options = { method, headers: { "Content-Type": "application/json" } };
  if (body !== undefined) options.body = typeof body === "string" ? body : JSON.stringify(body);
  const res = await fetch(base + path, options);
  const text = await res.text();
  console.log(`${method.padEnd(6)} ${path.padEnd(9)} -> ${res.status} ${text || "(no body)"}`);
}

await call("POST", "/notes", { text: "Buy milk" });
await call("POST", "/notes", { text: "Call Sam" });
await call("GET", "/notes");
await call("PUT", "/notes/2", { text: "Call Sam at 5" });
await call("DELETE", "/notes/1");
await call("GET", "/notes/1");
await call("POST", "/notes", "{not json");
await call("POST", "/notes", { text: "" });
await call("PATCH", "/notes/2", { text: "x" });
await call("GET", "/notes");
server.close();
```

Output:

```
POST   /notes    -> 201 {"id":1,"text":"Buy milk"}
POST   /notes    -> 201 {"id":2,"text":"Call Sam"}
GET    /notes    -> 200 [{"id":1,"text":"Buy milk"},{"id":2,"text":"Call Sam"}]
PUT    /notes/2  -> 200 {"id":2,"text":"Call Sam at 5"}
DELETE /notes/1  -> 204 (no body)
GET    /notes/1  -> 404 {"error":"note not found"}
POST   /notes    -> 400 {"error":"invalid JSON"}
POST   /notes    -> 400 {"error":"text is required"}
PATCH  /notes/2  -> 405 {"error":"method not allowed"}
GET    /notes    -> 200 [{"id":2,"text":"Call Sam at 5"}]
```

The POSTs return **201 Created** with the id the server chose. The PUT replaces note 2 (**200**); the DELETE returns **204** with no body, and reading the deleted note gives **404**. Malformed JSON makes `JSON.parse` throw, which the `catch` turns into **400**; an empty `text` fails validation, also **400**. PATCH is not supported, so the answer is **405** with an `Allow` header. The notes live in a `Map`, so they vanish when the server stops.

**Example 2: a session cookie and a CSRF token.** The server has a login route that creates a session and a "transfer" route that changes data. The client plays both the real page and an attacker. Real session IDs and tokens are random, so the program never prints them.

```javascript
import http from "node:http";
import { randomBytes } from "node:crypto";

const sessions = new Map();   // session id -> { user, csrfToken }

function parseCookies(header = "") {
  return Object.fromEntries(
    header.split(";").filter(Boolean).map((part) => part.trim().split("=")));
}

const server = http.createServer((req, res) => {
  const session = sessions.get(parseCookies(req.headers.cookie).sid);

  if (req.url === "/login" && req.method === "POST") {
    // (A real server would check a password here.)
    const sid = randomBytes(16).toString("hex");
    const csrfToken = randomBytes(16).toString("hex");
    sessions.set(sid, { user: "ada", csrfToken });
    res.setHeader("Set-Cookie",
      `sid=${sid}; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=3600`);
    res.writeHead(200, { "Content-Type": "application/json" });
    return res.end(JSON.stringify({ csrfToken }));
  }

  if (req.url === "/transfer" && req.method === "POST") {
    if (!session) { res.writeHead(401); return res.end("log in first"); }
    if (req.headers["x-csrf-token"] !== session.csrfToken) {
      res.writeHead(403); return res.end("bad or missing CSRF token");
    }
    res.writeHead(200); return res.end(`transfer done for ${session.user}`);
  }
  res.writeHead(404); res.end("not found");
});

await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
const base = `http://127.0.0.1:${server.address().port}`;

const post = (path, headers = {}) =>
  fetch(base + path, { method: "POST", headers });

// 1. No session cookie at all.
let res = await post("/transfer");
console.log("no cookie:   ", res.status, await res.text());

// 2. Log in. The browser would store the cookie; here we keep it ourselves.
res = await post("/login");
const setCookie = res.headers.get("set-cookie");
const cookie = setCookie.split(";")[0];                 // "sid=..."
const { csrfToken } = await res.json();
console.log("cookie flags:", setCookie.split("; ").slice(1).join(", "));

// 3. A forged request: it has the cookie (browsers attach cookies
//    automatically) but the attacker's page cannot know the token.
res = await post("/transfer", { Cookie: cookie });
console.log("forged:      ", res.status, await res.text());

// 4. The real page sends the cookie and the token.
res = await post("/transfer", { Cookie: cookie, "X-CSRF-Token": csrfToken });
console.log("genuine:     ", res.status, await res.text());
server.close();
```

Output:

```
no cookie:    401 log in first
cookie flags: HttpOnly, Secure, SameSite=Lax, Path=/, Max-Age=3600
forged:       403 bad or missing CSRF token
genuine:      200 transfer done for ada
```

Without a session cookie, the server answers **401**: it does not know who you are. Login creates two random values, 16 random bytes each, written as 32 hexadecimal characters: the session ID goes into an `HttpOnly`, `Secure`, `SameSite=Lax` cookie, and the CSRF token goes into the response body, where only the real page's own script can read it. The forged request carries the cookie, as a browser would attach it, but has no token, so the server refuses it with **403**. The genuine request has both and succeeds. In a real browser, `SameSite=Lax` would usually stop the forged cross-site POST from carrying the cookie at all; using both defences is called **defence in depth**. (Browsers treat `localhost` as secure, so `Secure` cookies work during local development.)

**Example 3: a CORS preflight.** The server allows one front-end origin. The client imitates the OPTIONS preflight that a browser sends before a cross-origin PUT with a JSON body, once from the allowed origin and once from another site.

```javascript
import http from "node:http";

const ALLOWED = new Set(["https://app.example.com"]);

const server = http.createServer((req, res) => {
  const origin = req.headers.origin;
  if (ALLOWED.has(origin)) {
    res.setHeader("Access-Control-Allow-Origin", origin);
    res.setHeader("Vary", "Origin");
  }
  if (req.method === "OPTIONS") {               // the preflight request
    res.setHeader("Access-Control-Allow-Methods", "GET, PUT");
    res.setHeader("Access-Control-Allow-Headers", "Content-Type");
    res.writeHead(204);
    return res.end();
  }
  res.writeHead(200, { "Content-Type": "application/json" });
  res.end('{"ok":true}');
});

await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
const url = `http://127.0.0.1:${server.address().port}/api/profile`;

// Imitate what a browser sends before a cross-origin PUT with JSON.
for (const origin of ["https://app.example.com", "https://evil.example"]) {
  const res = await fetch(url, {
    method: "OPTIONS",
    headers: {
      Origin: origin,
      "Access-Control-Request-Method": "PUT",
      "Access-Control-Request-Headers": "content-type",
    },
  });
  const allow = res.headers.get("access-control-allow-origin");
  console.log(origin.padEnd(24), res.status,
    "allow-origin:", allow ?? "(none)",
    "->", allow === origin ? "browser sends the PUT" : "browser blocks it");
}
server.close();
```

Output:

```
https://app.example.com  204 allow-origin: https://app.example.com -> browser sends the PUT
https://evil.example     204 allow-origin: (none) -> browser blocks it
```

Both preflights get 204, but only the allowed origin is named in `Access-Control-Allow-Origin`. The browser compares that header with the page's origin: for `app.example.com` they match, so it sends the real PUT; for the other site the header is missing, so it reports a CORS error to the page. `Vary: Origin` stops caches reusing one origin's answer for another.

## Common mistakes

- Using GET for actions that change data, such as `/delete?id=3`.
- Returning 200 for every response and putting the real result in the body, so clients cannot react to errors properly.
- Trusting checks done in the browser; every input must be validated again on the server.
- Building SQL or HTML by pasting user input into strings.
- Session IDs that are short, predictable or sent over plain HTTP.
- Fixing a CORS error by allowing every origin with credentials, instead of naming the origins that need access.
- Believing CORS protects an API from scripts and other servers; it only governs what browsers let pages read.

## Key terms

- **HTTP**: the request–response protocol used between web clients and servers.
- **method**: the verb of an HTTP request, such as GET, POST, PUT or DELETE.
- **status code**: the three-digit number in a response that reports the outcome.
- **idempotent**: having the same effect whether a request is sent once or several times.
- **API**: a defined interface through which one program uses another.
- **REST**: an architectural style in which resources have URLs and are handled with standard HTTP methods.
- **JSON**: a text format for structured data, widely used by web APIs.
- **cookie**: a small piece of data a server asks the browser to store and send back.
- **session**: server-side state linked to a browser through a random ID in a cookie.
- **origin**: the scheme, host and port of a URL.
- **same-origin policy**: the browser rule that pages cannot read responses from other origins.
- **CORS**: a system of headers by which a server allows chosen origins to read its responses.
- **preflight**: an OPTIONS request a browser sends to ask permission before certain cross-origin requests.
- **XSS**: an attack that injects script into pages other users view.
- **CSRF**: an attack that makes a logged-in user's browser send an unwanted request.
- **CSRF token**: a secret value that real pages include in requests so forged ones can be rejected.
- **parameterised query**: a database query with placeholders, whose values are sent separately as data.

## Check yourself

1. Which methods in the table are idempotent but not safe?
Answer: PUT and DELETE; they change the server, but repeating them gives the same result.

2. A client sends `POST /orders` and a new order is created. Which status code and header should the response carry?
Answer: 201 Created, with a `Location` header giving the URL of the new order.

3. Your API receives `{"qty": "ten"}` where a number is required. Which status class and code fit?
Answer: a 4xx client error, typically 400 Bad Request (some APIs use 422).

4. What does the `HttpOnly` cookie attribute protect against?
Answer: it stops page JavaScript from reading the cookie, so an XSS bug cannot steal the session ID.

5. Are `https://shop.example.com` and `https://shop.example.com:8443` the same origin?
Answer: no; the ports differ (443 by default versus 8443), so they are different origins.

6. Why can't an attacker's page simply read a victim's CSRF token from the bank's page?
Answer: the same-origin policy stops the attacker's page from reading responses from the bank's origin.

7. A request works when sent from a command-line script but fails in the browser with a CORS error. Why?
Answer: CORS is enforced only by browsers; the server is not sending an `Access-Control-Allow-Origin` header that allows the page's origin.

8. What is the root cause shared by XSS and SQL injection, and the general cure?
Answer: untrusted data is mixed into code (HTML or SQL) and interpreted as instructions; the cure is to keep data separate, by escaping output and using parameterised queries.

## Sources and further reading
- [MDN Web Docs](https://developer.mozilla.org): the HTTP section (overview, messages, methods, status codes, cookies, CORS, Content Security Policy) and "Website security" in the server-side learning area.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "HTTP", "REST", "JSON", "HTTP cookie", "Same-origin policy", "Cross-origin resource sharing", "Cross-site request forgery" and "SQL injection".
- [Wikibooks](https://en.wikibooks.org): books on web development and on JavaScript.
- [MIT OpenCourseWare](https://ocw.mit.edu): computer systems security course materials, including web security lectures.
- [Python documentation](https://docs.python.org/3/): the `http.server`, `http.cookies` and `sqlite3` module pages, for the same ideas in Python.
