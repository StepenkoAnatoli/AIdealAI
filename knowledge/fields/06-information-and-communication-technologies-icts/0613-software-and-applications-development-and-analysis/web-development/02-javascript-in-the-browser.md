---
title: JavaScript in the browser
subject: 0613/web-development
order: 2
levels: [3, 6]
sources: [mdn, wikipedia-en, wikibooks]
further_reading: [mit-ocw]
---
# JavaScript in the browser

HTML gives a page its structure and CSS its appearance, but a page that only uses those two cannot react to anything. JavaScript is the programming language that every web browser runs, and it is what makes pages interactive: menus that open, forms that check their input before sending, maps you can drag, chat windows that update without reloading. This lesson covers the core of the language, how JavaScript reads and changes a page through the DOM, how it responds to events, how it talks to servers with `fetch`, why so much browser code is *asynchronous* (built on promises and `async`/`await`), and how modules split a program into files. You should already know basic HTML and have met variables, loops and functions in some language.

## The language in brief

JavaScript was created at Netscape in 1995 by Brendan Eich. Despite the name, it is not related to Java; the name was chosen largely for marketing. The language is standardised by Ecma International under the name **ECMAScript** (standard ECMA-262), and a new edition appears every year. The 2015 edition (often called ES6) was the biggest update, adding much of what modern code relies on.

The essentials:

```javascript
const name = "Ada";          // const: cannot be reassigned
let count = 3;               // let: can be reassigned
count = count + 1;

const scores = [70, 85, 92];                 // array
const user = { name: "Ada", age: 36 };       // object (key-value pairs)

function average(list) {
  let total = 0;
  for (const x of list) total += x;
  return total / list.length;
}
const double = (x) => x * 2;                 // arrow function

console.log(`${user.name} has ${scores.length} scores`);   // template string
```

A few points trip people up:

- **Use `const` by default and `let` when you must reassign.** The old keyword `var` has confusing scope rules; avoid it in new code.
- **JavaScript is dynamically typed.** A variable can hold any type, and the language converts types silently in some operations: `"5" + 1` is the string `"51"`, while `"5" - 1` is the number 4.
- **Use `===`, not `==`.** The strict operator `===` compares without converting types, so `0 === ""` is false; the loose `0 == ""` is true.
- **There are two "nothing" values.** `undefined` means a value was never set; `null` means "deliberately empty".
- **Functions are values.** You can store them in variables, pass them to other functions and return them. This is why so much browser code passes a function to be called later (a **callback**).

Arrays have powerful built-in methods that take functions: `scores.map(double)` gives `[140, 170, 184]`, `scores.filter(s => s > 80)` gives `[85, 92]`, and `scores.reduce((a, b) => a + b, 0)` gives 247.

## The DOM: reading and changing the page

When the browser loads HTML, it builds the **Document Object Model**, a tree of objects, one for each element. JavaScript reaches that tree through the global `document` object. The main operations are:

| Task | Code |
|---|---|
| find one element | `document.querySelector("#list")` |
| find all matching | `document.querySelectorAll("li.done")` |
| change text | `el.textContent = "Hello"` |
| change an attribute | `el.setAttribute("href", "/shop")` |
| change classes | `el.classList.add("open")`, `.remove()`, `.toggle()` |
| change one style | `el.style.color = "red"` |
| create and insert | `const li = document.createElement("li"); list.append(li);` |
| remove | `el.remove()` |

`querySelector` takes the same selectors as CSS, which is convenient. Changing classes and letting CSS do the styling is usually better than setting styles one by one from JavaScript, because it keeps appearance in the style sheet.

Two security notes matter from the start. Setting `textContent` always treats the value as plain text. Setting `innerHTML` parses it as HTML, so if the value contains text typed by a user, an attacker can inject a `<script>` or an `<img onerror=...>` and run code in other people's browsers (cross-site scripting, covered in the next lesson). Use `textContent` for user data.

Where you put your script matters too. A script in the `<head>` runs before the body exists, so `querySelector` finds nothing. Either put `<script>` at the end of the body, or add the `defer` attribute, which loads the script while the page parses and runs it after the document is ready. Module scripts, described below, are deferred automatically.

## Events

Browser programs are **event-driven**: instead of running from top to bottom and stopping, they set things up and then wait for something to happen, such as a click, a key press, a form being submitted or data arriving. You register a function to run when an event occurs:

```javascript
button.addEventListener("click", (event) => {
  console.log("clicked", event.target);
});
```

The function receives an **event object** describing what happened. `event.target` is the element where the event started. Common event types include `click`, `input` (a field's value changed), `change`, `submit`, `keydown`, and `DOMContentLoaded` (the HTML has been parsed).

Many events have a **default action**: submitting a form loads a new page, clicking a link navigates. Calling `event.preventDefault()` stops it, which is what you do when JavaScript will handle a form itself.

Events also **bubble**: a click on a button inside a list item is delivered first to the button, then to the `<li>`, then the `<ul>`, and so on up to the document. This allows **event delegation**: one listener on a parent handles events from all its children, including children added later. It is simpler and uses less memory than adding a listener to every child. Worked example 1 uses it.

## Asynchronous code and the event loop

JavaScript in a page runs on a single **main thread**, the same thread that handles drawing and user input. If your code runs a long loop, the page freezes: buttons stop responding and nothing repaints. So slow operations, such as network requests and timers, are **asynchronous**: you start them, carry on, and get the result later.

The browser manages this with the **event loop**. Roughly:

1. Run the current script to the end.
2. Run every waiting **microtask** (mostly promise callbacks), including any new ones they add.
3. Possibly redraw the page.
4. Take the next **task** from the queue (a timer that has fired, a click, a network event) and run it, then go back to step 2.

Because of this, `setTimeout(f, 0)` does not run `f` immediately: it runs only after the current code and all microtasks have finished. Worked example 2 shows the exact order. The practical rule is to never block the main thread; break heavy work into pieces, or move it to a **Web Worker**, which runs code on a separate thread.

## Promises and async/await

Older code handled asynchronous results with nested callbacks, which became hard to read ("callback hell"). Modern JavaScript uses **promises**. A promise is an object standing for a value that will exist later. It is in one of three states: *pending*, *fulfilled* (it has a value) or *rejected* (it has an error). You attach what should happen next with `.then()` for success and `.catch()` for failure, and each `.then()` returns a new promise, so steps chain in a line instead of nesting.

The 2017 edition of ECMAScript added `async` and `await`, which let you write promise-based code that reads like ordinary step-by-step code:

```javascript
async function loadUser(id) {
  const response = await fetch(`/api/users/${id}`);
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return await response.json();
}
```

Inside an `async` function, `await` pauses *that function* until the promise settles, without blocking the main thread; other events keep being handled meanwhile. An `async` function always returns a promise. Errors become rejected promises, and you catch them with an ordinary `try`/`catch` around the `await`.

To run several operations at the same time, start them all and wait for them together:

| Helper | Waits for | Result |
|---|---|---|
| `Promise.all(list)` | all to fulfil, or the first rejection | array of values, or that error |
| `Promise.allSettled(list)` | all to finish either way | array of `{status, value/reason}` |
| `Promise.race(list)` | the first to settle | its value or error |
| `Promise.any(list)` | the first to fulfil | its value |

Writing `await` in a loop runs requests one after another; `Promise.all` runs them in parallel, which is often several times faster.

## Talking to servers with fetch

The `fetch` function makes an HTTP request and returns a promise for the response. By default it sends a GET; for other requests you pass options:

```javascript
const response = await fetch("/api/notes", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ text: "Buy milk" }),
});
```

Two details cause many bugs. First, the response arrives in two stages: `await fetch(...)` gives you the status and headers, and you must `await response.json()` (or `.text()`) to read the body. Second, **fetch only rejects when the request cannot be made at all**, for example when the network is down. A 404 or 500 response is still a successful *fetch*, so you must check `response.ok` (true for status 200 to 299) or `response.status` yourself.

For security, browsers restrict which other sites a page may read responses from. This is the same-origin policy and the CORS system that relaxes it, explained in the next lesson. Code you test from the command line does not have this restriction, which is why a request can work in a script and fail in the browser.

## Modules

Large programs are split into files. An **ES module** is a JavaScript file that `export`s the names it wants to share and `import`s what it needs from other modules. Everything else in the file stays private to it. In the browser, you load the entry point with:

```html
<script type="module" src="main.js"></script>
```

Module scripts are deferred, run in strict mode (which turns some silent mistakes into errors), and have their own scope, so their top-level variables do not leak into the global namespace. A module can have many **named exports** (`export function withVat`) and at most one **default export** (`export default ...`). Imports are resolved before the code runs, so the browser can fetch all needed files early. Worked example 4 shows two modules working together.

Real projects usually also use a **package manager** such as npm to install other people's modules, and often a **bundler** that combines many modules into a few optimised files for production. The same `import`/`export` syntax works in Node.js, which runs JavaScript outside the browser, on servers and on developers' machines.

## Worked examples

**Example 1: a shopping list with events and delegation.** This page has a form to add items and a Remove button on each item. The script's last lines act like a user: they add three items and press the second Remove button. Open the file in a browser and look in the developer tools console, or run it in a test environment that provides a DOM (it was checked with the jsdom library under Node.js).

```html
<!DOCTYPE html>
<html lang="en">
<body>
  <form id="add-form">
    <label for="item">New item</label>
    <input id="item">
    <button>Add</button>
  </form>
  <ul id="list"></ul>
  <script>
    const form = document.querySelector("#add-form");
    const input = document.querySelector("#item");
    const list = document.querySelector("#list");

    function addItem(text) {
      const li = document.createElement("li");
      li.textContent = text + " ";
      const remove = document.createElement("button");
      remove.textContent = "Remove";
      remove.className = "remove";
      li.append(remove);
      list.append(li);
    }

    form.addEventListener("submit", (event) => {
      event.preventDefault();          // stop the page from reloading
      if (input.value.trim() !== "") addItem(input.value.trim());
      input.value = "";
    });

    // One listener on the list handles every Remove button (delegation).
    list.addEventListener("click", (event) => {
      if (event.target.matches("button.remove")) {
        event.target.closest("li").remove();
      }
    });

    // Simulate a user: add three items, then remove the second.
    for (const text of ["milk", "bread", "eggs"]) {
      input.value = text;
      form.requestSubmit();
    }
    list.querySelectorAll("button.remove")[1].click();
    console.log(list.children.length, "items");
    const names = Array.from(list.children, (li) => li.firstChild.textContent.trim());
    console.log(names.join(", "));
  </script>
</body>
</html>
```

Console output:

```
2 items
milk, eggs
```

Step by step: `requestSubmit()` fires the form's `submit` event just as pressing Add would. The handler calls `preventDefault()`, so the page does not reload, then builds an `<li>` with `textContent` (safe for any text the user types) and a button. After three submits the list holds milk, bread and eggs. The click on the second Remove button starts at the button and bubbles up to the `<ul>`, where the single delegated listener checks `event.target.matches("button.remove")` and removes the nearest `<li>`: bread. Because the listener is on the list, buttons created later work without any extra code.

**Example 2: the order in which code runs.** Run with Node.js (or paste into a browser console).

```javascript
console.log("1: start");

setTimeout(() => console.log("5: timeout callback"), 0);

Promise.resolve().then(() => console.log("3: promise callback"));
queueMicrotask(() => console.log("4: microtask"));

console.log("2: end of script");
```

Output:

```
1: start
2: end of script
3: promise callback
4: microtask
5: timeout callback
```

The two `console.log` calls in the main script run first, in order, because the current script always runs to the end. Then the microtask queue is emptied: the promise callback and the `queueMicrotask` callback, in the order they were queued. Only after that does the event loop take the next task, the timer, even though its delay was 0.

**Example 3: fetch, errors and running requests together.** This program, run with Node.js 18 or later (which has the same `fetch` as browsers), starts a tiny test server on the local machine and then requests books from it. It is saved as `fetch_demo.mjs` so that top-level `await` is allowed.

```javascript
import http from "node:http";

// A tiny test server: /api/books/1 and /api/books/2 exist, others do not.
const books = { 1: { title: "Dune" }, 2: { title: "Emma" } };
const server = http.createServer((req, res) => {
  const id = req.url.split("/").pop();
  const book = books[id];
  res.writeHead(book ? 200 : 404, { "Content-Type": "application/json" });
  res.end(JSON.stringify(book ?? { error: "not found" }));
});
await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
const base = `http://127.0.0.1:${server.address().port}`;

async function getBook(id) {
  const response = await fetch(`${base}/api/books/${id}`);
  if (!response.ok) {                       // fetch does NOT reject on 404
    throw new Error(`HTTP ${response.status} for book ${id}`);
  }
  return response.json();                    // also returns a promise
}

// One request, with error handling.
try {
  const book = await getBook(1);
  console.log("got:", book.title);
  await getBook(99);
} catch (err) {
  console.log("error:", err.message);
}

// Several requests at once: wait for all of them.
const titles = await Promise.all([1, 2].map(getBook));
console.log("all:", titles.map((b) => b.title));

// Wait for all, but keep going even if some fail.
const results = await Promise.allSettled([1, 99].map(getBook));
console.log("settled:", results.map((r) => r.status));

server.close();
```

Output:

```
got: Dune
error: HTTP 404 for book 99
all: [ 'Dune', 'Emma' ]
settled: [ 'fulfilled', 'rejected' ]
```

The request for book 99 gets a 404 response. `fetch` itself succeeds, so without the `response.ok` check the code would carry on and treat the error JSON as a book. With the check, `getBook` throws, the `await` rethrows inside the `try`, and the `catch` prints the message. `Promise.all` starts both requests before waiting, so they overlap. `Promise.allSettled` never rejects; it reports each outcome, which suits pages that should show whatever loaded.

**Example 4: two modules.** Save these as two files in one folder and run `node main.mjs` (in a browser, load `main.mjs` with `<script type="module">`).

```javascript
// prices.mjs: a module. Only exported names are visible outside.
const VAT_RATE = 0.2;                 // private to this module

export function withVat(net) {
  return Math.round(net * (1 + VAT_RATE) * 100) / 100;
}

export default function formatPrice(amount) {
  return "£" + amount.toFixed(2);
}
```

```javascript
// main.mjs: imports from the other module.
import formatPrice, { withVat } from "./prices.mjs";

const basket = [9.99, 4.5, 20];
const total = basket.map(withVat).reduce((a, b) => a + b, 0);
console.log(basket.map(withVat));
console.log("total:", formatPrice(total));
console.log(typeof VAT_RATE);        // not visible here
```

Output:

```
[ 11.99, 5.4, 24 ]
total: £41.39
undefined
```

Checking the numbers: 9.99 × 1.2 = 11.988, rounded to 11.99; 4.5 × 1.2 = 5.4; 20 × 1.2 = 24; the total is 41.39. `VAT_RATE` was never exported, so in `main.mjs` it does not exist and `typeof` reports `undefined`. Rounding to whole pence with `Math.round(x * 100) / 100` matters because binary floating point cannot store most decimals exactly: 4.5 × 1.2 on its own gives 5.3999999999999995. Real shops usually store money as whole cents or pence to avoid this.

## Common mistakes

- Running a script before the elements it looks for exist; use `defer`, a module script or a script at the end of the body.
- Putting user input into `innerHTML`, which allows script injection; use `textContent`.
- Forgetting `event.preventDefault()` on a form that JavaScript handles, so the page reloads and the work is lost.
- Assuming `fetch` rejects on 404 or 500; always check `response.ok`.
- Forgetting `await` (or `return`) before a promise, so the code gets a pending promise instead of a value.
- Writing `await` inside a loop when the requests are independent, instead of using `Promise.all`.
- Using `==` and being surprised by type conversion; use `===`.
- Running long computations on the main thread, freezing the page.

## Key terms

- **ECMAScript**: the official standard that defines the JavaScript language.
- **DOM**: the tree of objects representing the page, which JavaScript reads and changes.
- **event**: something that happens, such as a click or key press, that code can respond to.
- **event listener**: a function registered to run when a given event occurs.
- **bubbling**: an event travelling from the element where it began up through its ancestors.
- **event delegation**: handling events from many children with one listener on their parent.
- **main thread**: the single thread that runs page scripts, layout and drawing.
- **event loop**: the mechanism that runs queued tasks and microtasks one at a time.
- **promise**: an object representing a value that will be available later, or an error.
- **async/await**: syntax for writing promise-based code as if it were step by step.
- **fetch**: the browser function for making HTTP requests, which returns a promise.
- **module**: a file that exports some names and imports others, with its own private scope.

## Check yourself

1. What is the difference between `let` and `const`?
Answer: a `let` variable can be reassigned; a `const` variable cannot (though an object it refers to can still be changed).

2. What do `"7" + 2` and `"7" - 2` evaluate to?
Answer: `"72"` (the `+` joins strings) and `5` (the `-` converts the string to a number).

3. Why is `textContent` safer than `innerHTML` for showing text a user typed?
Answer: `textContent` always treats the value as plain text, while `innerHTML` parses it as HTML, so it could run injected scripts.

4. A page has 200 rows, each with a Delete button. How can you handle all the clicks with one listener?
Answer: add one click listener to the table or list that contains them and check `event.target` (event delegation), relying on clicks bubbling up.

5. Why does `setTimeout(f, 0)` not run `f` immediately?
Answer: the callback is a task; it runs only after the current script and all waiting microtasks have finished.

6. A `fetch` to a URL that does not exist on the server returns status 404. Does the promise reject?
Answer: no; it fulfils with a response whose `ok` is false and `status` is 404. It rejects only if the request could not be made at all.

7. You need data from three independent APIs. Why is `Promise.all` faster than three `await`s in a row?
Answer: `Promise.all` lets all three requests run at the same time, so the total wait is about the slowest one, not the sum of all three.

8. What can another module see of a module's top-level variables that are not exported?
Answer: nothing; unexported names are private to the module.

## Sources and further reading
- [MDN Web Docs](https://developer.mozilla.org): the JavaScript Guide, "Introduction to events", "Using promises", "Using the Fetch API", "JavaScript modules", and the page on the event loop and microtasks.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "JavaScript", "ECMAScript", "Document Object Model" and "Ajax (programming)".
- [Wikibooks](https://en.wikibooks.org): the "JavaScript" book.
- [MIT OpenCourseWare](https://ocw.mit.edu): web programming and software construction course materials.
