---
title: HTML and CSS
subject: 0613/web-development
order: 1
levels: [2, 3, 6]
sources: [mdn, wikipedia-en, wikibooks]
further_reading: [mit-ocw]
---
# HTML and CSS

Every web page you have ever seen is built on two languages. HTML (HyperText Markup Language) says what the parts of a page *are*: this is a heading, this is a list, this is a button. CSS (Cascading Style Sheets) says how those parts should *look*: their colours, sizes, spacing and position on the screen. This lesson explains how an HTML document is structured, why "semantic" HTML matters for search engines and for people who use screen readers, how CSS chooses which rules apply to which elements, how the box model decides sizes, how flexbox and grid lay out a page, and how one page can adapt to a phone and a wide monitor. Keeping meaning (HTML) and appearance (CSS) apart is one of the oldest and most useful ideas in web development.

## The structure of an HTML document

An HTML document is a tree of **elements**. Most elements are written as a start tag, some content and an end tag: `<p>Hello</p>` is a paragraph. Some elements, such as `<img>` and `<input>`, are **void elements** with no content and no end tag. Elements can carry **attributes**, written inside the start tag as `name="value"`, for example `<a href="/shop">Shop</a>`, where `href` gives the link's destination.

A minimal complete page looks like this:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Bike shop</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <h1>Bike shop</h1>
  <p>Repairs while you wait.</p>
</body>
</html>
```

Each line has a job:

- `<!DOCTYPE html>` tells the browser to use modern standards mode.
- `<html lang="en">` is the root element; `lang` tells screen readers and translators which language the text is in.
- `<head>` holds information *about* the page: the character encoding, the title shown in the browser tab, links to style sheets.
- The `viewport` line tells phones not to pretend to be a wide desktop screen; without it, responsive design does not work properly.
- `<body>` holds everything the user actually sees.

Because elements nest, the browser builds them into a tree called the **DOM** (Document Object Model). In the page above, `html` is the parent of `head` and `body`, and `body` is the parent of `h1` and `p`. Tags must close in the reverse order they opened: `<p><em>hi</em></p>` is correct, `<p><em>hi</p></em>` is not. Browsers try to repair broken HTML, but different repairs can give surprising results, so it is worth checking pages with a validator.

The HTML standard is maintained as a "living standard" by WHATWG (the Web Hypertext Application Technology Working Group), which means it is updated continuously rather than in numbered versions. The name "HTML5" is still used informally for modern HTML.

## Semantic HTML

You could build a whole page from `<div>` (a generic block) and `<span>` (a generic piece of inline text) and style it to look right. But then the page would have no meaning that a machine can read. **Semantic** elements describe the role of their content:

| Element | Meaning |
|---|---|
| `<header>`, `<footer>` | introductory or closing content for the page or a section |
| `<nav>` | a block of main navigation links |
| `<main>` | the main content of the page (one per page) |
| `<article>` | a self-contained item, such as a blog post or product card |
| `<section>` | a themed group of content, usually with its own heading |
| `<aside>` | related but secondary content, such as a sidebar |
| `<h1>` to `<h6>` | headings, from most to least important |
| `<ul>`, `<ol>`, `<li>` | unordered and ordered lists and their items |
| `<button>` | something the user presses to do an action |
| `<a>` | a link that takes the user somewhere |
| `<table>`, `<th>`, `<td>` | tabular data, with header and data cells |

Semantic HTML helps three groups. Search engines understand what is important on the page. Developers can read the code more easily. Most importantly, **assistive technologies** such as screen readers use the elements to let users jump straight to the navigation, the main content or the next heading. A `<button>` also works with the keyboard for free: it can be reached with the Tab key and pressed with Enter or Space. A `<div>` made to look like a button does none of this unless the developer adds it all by hand.

Headings should form an outline, like the chapters and sections of a book: one `<h1>` for the page's subject, `<h2>` for main sections, `<h3>` inside those, without skipping levels. Choose the heading level for its place in the outline, and change its size with CSS, never the other way round.

## Accessibility

**Accessibility** (often written a11y, because 11 letters sit between the a and the y) means making a site usable by as many people as possible, including people who are blind or have low vision, are deaf, cannot use a mouse, or have cognitive disabilities. The main international guideline is WCAG, the Web Content Accessibility Guidelines from the W3C; version 2.2 became a W3C Recommendation in 2023. Many countries require public-sector sites, and increasingly businesses, to meet WCAG.

A few habits cover a large share of real problems:

- **Text alternatives.** Every meaningful image needs an `alt` attribute describing it: `<img src="map.png" alt="Map showing the shop on King Street">`. A purely decorative image gets an empty `alt=""` so screen readers skip it.
- **Labels for form fields.** Connect a `<label>` to its input with `for` and `id`, so a screen reader announces "Email" when the field gets focus, and clicking the label focuses the field.
- **Keyboard use.** Everything that works with a mouse must work with the keyboard, and the element with focus must be visible. Do not remove the focus outline without providing a clear replacement.
- **Colour contrast.** Text must stand out from its background. WCAG level AA asks for a contrast ratio of at least 4.5:1 for normal text and 3:1 for large text. Never use colour alone to carry meaning; add text or an icon, because some users cannot tell red from green.
- **Real elements first.** Use native HTML elements before reaching for ARIA attributes (Accessible Rich Internet Applications), which add roles and states for custom widgets. Wrong ARIA is worse than none.

## CSS rules, selectors and the cascade

A CSS **rule** has a **selector** that picks elements and a block of **declarations**, each a property and a value:

```css
nav a {
  color: white;
  text-decoration: none;
}
```

This rule selects every `<a>` that is inside a `<nav>` and makes it white with no underline. The common kinds of selectors are:

| Selector | Picks | Example |
|---|---|---|
| type | elements by tag name | `p` |
| class | elements with `class="note"` | `.note` |
| id | the element with `id="intro"` | `#intro` |
| attribute | elements with an attribute | `a[href]` |
| descendant | `b` anywhere inside `a` | `article p` |
| child | `b` directly inside `a` | `ul > li` |
| pseudo-class | elements in a state | `a:hover`, `li:first-child` |
| pseudo-element | a part of an element | `p::first-line` |

When several rules set the same property on the same element, the browser must decide which wins. This process is the **cascade**, and it considers, roughly in order: importance (`!important` declarations beat normal ones), origin (the page's styles beat the browser's defaults), **specificity**, and finally order (the later rule wins).

Specificity is counted as three numbers (a, b, c): a is the number of id selectors, b the number of class, attribute and pseudo-class selectors, c the number of type selectors and pseudo-elements. They are compared left to right, like digits that never carry, so `#intro` (1,0,0) beats `.note.big.red` (0,3,0). Inline styles written in a `style` attribute beat all selectors. A practical lesson follows: prefer classes for styling, avoid ids and `!important`, and keep specificity low and even so that later rules can override earlier ones easily.

Some properties, such as `color` and `font-family`, are **inherited**: a paragraph takes its colour from its parent unless told otherwise. Others, such as `border` and `margin`, are not.

## The box model

Every element is drawn as a rectangular box made of four layers, from the inside out:

1. **content**: the text or image itself, sized by `width` and `height`;
2. **padding**: space between the content and the border, which shows the background colour;
3. **border**: a line around the padding;
4. **margin**: transparent space outside the border that pushes other boxes away.

By default (`box-sizing: content-box`), `width` sets only the content. A box with `width: 300px`, `padding: 20px` and `border: 5px` is therefore 300 + 2×20 + 2×5 = 350 pixels wide on screen, plus its margins. This surprises nearly everyone, so most modern style sheets start with:

```css
*, *::before, *::after { box-sizing: border-box; }
```

With `border-box`, `width` includes the padding and border, so the box above is exactly 300 pixels wide and the content shrinks to 250. One more surprise: the vertical margins of neighbouring blocks **collapse**, so a 20px bottom margin above a 30px top margin gives a 30px gap, not 50px.

Elements are also either **block** (start on a new line and take the full width available, like `<p>` and `<div>`) or **inline** (flow inside a line of text, like `<a>` and `<em>`). The `display` property changes this, and it is also how flexbox and grid are switched on.

## Layout with flexbox and grid

For years, page layout in CSS relied on tricks such as floats. Two layout systems now do the job properly.

**Flexbox** (`display: flex`) arranges children in one dimension, a row or a column. The container controls direction (`flex-direction`), spacing along the main axis (`justify-content`), alignment across it (`align-items`), wrapping (`flex-wrap`) and gaps (`gap`). Each child can say how it grows and shrinks with `flex-grow`, `flex-shrink` and `flex-basis`. A navigation bar is a classic flexbox job:

```css
nav ul {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
}
```

When a flex container has spare room, it shares it among the children in proportion to their `flex-grow` values. Centring something both ways, once a famous CSS puzzle, is now `display: flex; justify-content: center; align-items: center;`.

**Grid** (`display: grid`) arranges children in two dimensions, rows and columns at once. You define tracks, and children fill the cells or are placed on named areas:

```css
.page {
  display: grid;
  grid-template-columns: 200px 1fr 2fr;
  gap: 20px;
}
```

The `fr` unit means "a fraction of the remaining space": after the fixed 200px column and the gaps are taken away, the rest is split into three shares, one for the second column and two for the third. A rough rule: use flexbox for a line of things (a toolbar, a row of buttons), grid for the overall page and for card galleries.

## Responsive design

A **responsive** page adapts to the screen it is on, from a small phone to a wide monitor, using one set of HTML. The main tools are:

- **The viewport meta tag**, shown earlier, so that phones report their real width.
- **Relative units.** `rem` is relative to the root font size, `%` to the parent, `vw` and `vh` to the viewport's width and height. Using them instead of fixed pixels lets layouts and text scale.
- **Flexible images.** `img { max-width: 100%; height: auto; }` stops images from overflowing small screens.
- **Media queries**, which apply rules only when a condition is true:

```css
.cards { display: grid; grid-template-columns: 1fr; gap: 1rem; }

@media (min-width: 700px) {
  .cards { grid-template-columns: repeat(3, 1fr); }
}
```

This is the **mobile-first** approach: write the simple one-column layout first, then add columns as the screen grows. The width where the layout changes is called a **breakpoint**; choose breakpoints where your content starts to look wrong, not to match particular phone models. Grid can even adapt without media queries: `grid-template-columns: repeat(auto-fit, minmax(200px, 1fr))` fits as many columns of at least 200px as there is room for.

Test responsive pages by resizing the window and with the device mode in your browser's developer tools, which every major browser includes.

## Worked examples

**Example 1: an automatic accessibility check.** Browsers' developer tools and dedicated checkers look for common accessibility faults. This small Python program, using the standard `html.parser` module, does three such checks: images without `alt`, heading levels that skip, and inputs without a label.

```python
from html.parser import HTMLParser

PAGE = """
<!DOCTYPE html>
<html lang="en">
<body>
  <h1>Bike shop</h1>
  <img src="logo.png">
  <h3>Opening hours</h3>
  <img src="map.png" alt="Map showing the shop on King Street">
  <label for="email">Email</label>
  <input id="email" type="email">
  <input id="phone" type="tel">
</body>
</html>
"""

class Checker(HTMLParser):
    def __init__(self):
        super().__init__()
        self.last_level = 0
        self.labelled = set()
        self.inputs = []
        self.problems = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            level = int(tag[1])
            if level > self.last_level + 1:
                self.problems.append(f"heading jumps from h{self.last_level} to h{level}")
            self.last_level = level
        elif tag == "img" and "alt" not in attrs:
            self.problems.append(f"image {attrs.get('src')} has no alt text")
        elif tag == "label" and "for" in attrs:
            self.labelled.add(attrs["for"])
        elif tag == "input":
            self.inputs.append(attrs.get("id"))

    def report(self):
        for field in self.inputs:
            if field not in self.labelled:
                self.problems.append(f"input #{field} has no label")
        return self.problems

checker = Checker()
checker.feed(PAGE)
for problem in checker.report():
    print("-", problem)
```

Output:

```
- image logo.png has no alt text
- heading jumps from h1 to h3
- input #phone has no label
```

Step by step: the parser calls `handle_starttag` for each tag in document order. The logo has no `alt`, so it is reported first. The heading goes from level 1 straight to level 3, skipping 2. The map image has `alt`, so it passes. The email field's `id` matches a label's `for`, but the phone field's does not. The fixes are to add `alt="Bike shop logo"`, change `<h3>` to `<h2>` (and restyle it if it looks too big), and add `<label for="phone">Phone</label>`. Automated checks catch only some problems; whether alt text is actually *useful* still needs a person.

**Example 2: computing specificity.** This JavaScript program (run with Node.js) counts specificity for simple selectors and finds the strongest. It handles the common cases in the table above, not every selector the standard allows.

```javascript
// Count (ids, classes/attributes/pseudo-classes, elements/pseudo-elements)
// for simple selectors. Real browsers handle more cases, such as :not().
function specificity(selector) {
  const ids = (selector.match(/#[\w-]+/g) || []).length;
  const classes = (selector.match(/\.[\w-]+|\[[^\]]+\]|(?<!:):[\w-]+/g) || []).length;
  const pseudoElements = (selector.match(/::[\w-]+/g) || []).length;
  const withoutOthers = selector
    .replace(/#[\w-]+|\.[\w-]+|\[[^\]]+\]|::?[\w-]+/g, " ");
  const elements = (withoutOthers.match(/[a-z][\w-]*/gi) || []).length;
  return [ids, classes, elements + pseudoElements];
}

function compare(a, b) {
  for (let i = 0; i < 3; i++) {
    if (a[i] !== b[i]) return a[i] - b[i];
  }
  return 0;
}

const rules = [
  "p",
  "article p",
  ".note",
  "p.note",
  "#intro",
  "nav a:hover",
  "a[href]",
  "p::first-line",
];
for (const r of rules) {
  console.log(r.padEnd(14), specificity(r).join(","));
}

const winner = rules.reduce((best, r) =>
  compare(specificity(r), specificity(best)) > 0 ? r : best);
console.log("highest:", winner);
```

Output:

```
p              0,0,1
article p      0,0,2
.note          0,1,0
p.note         0,1,1
#intro         1,0,0
nav a:hover    0,1,2
a[href]        0,1,1
p::first-line  0,0,2
highest: #intro
```

Notice that `.note` (0,1,0) beats `article p` (0,0,2): one class outweighs any number of type selectors, because the columns are compared left to right. A single id beats them all. If `p.note` and `a[href]`, both (0,1,1), set the same property on the same element, the one written later in the style sheet wins.

**Example 3: box sizes, flexbox and grid by arithmetic.** Layout engines are complicated, but the core sums are simple. This program reproduces three calculations from the lesson.

```javascript
// 1. The box model: how wide is the box on screen?
function outerWidth({ width, padding, border, margin, boxSizing }) {
  const borderBox = boxSizing === "border-box"
    ? width
    : width + 2 * padding + 2 * border;
  return { borderBox, withMargin: borderBox + 2 * margin };
}
console.log("content-box:", outerWidth({ width: 300, padding: 20, border: 5, margin: 10, boxSizing: "content-box" }));
console.log("border-box: ", outerWidth({ width: 300, padding: 20, border: 5, margin: 10, boxSizing: "border-box" }));

// 2. Flexbox: share free space in proportion to flex-grow.
function flexGrow(container, items) {
  const used = items.reduce((sum, it) => sum + it.basis, 0);
  const free = container - used;
  const totalGrow = items.reduce((sum, it) => sum + it.grow, 0);
  return items.map(it => it.basis + free * it.grow / totalGrow);
}
console.log("flex:", flexGrow(600, [
  { basis: 100, grow: 1 },
  { basis: 100, grow: 2 },
  { basis: 100, grow: 3 },
]));

// 3. Grid: 200px 1fr 2fr in an 800px container with 20px gaps.
const container = 800, fixed = 200, gaps = 2 * 20;
const oneFr = (container - fixed - gaps) / 3;
console.log("grid:", [fixed, oneFr, 2 * oneFr].map(x => x.toFixed(2)));
```

Output:

```
content-box: { borderBox: 350, withMargin: 370 }
border-box:  { borderBox: 300, withMargin: 320 }
flex: [ 150, 200, 250 ]
grid: [ '200.00', '186.67', '373.33' ]
```

Checking by hand: with `content-box` the visible box is 300 + 40 + 10 = 350, and margins add 20 more. In the flex row, the three items use 300 of 600 pixels, leaving 300 free; the grow values total 6, so the items get 50, 100 and 150 extra pixels. In the grid, 800 − 200 − 40 = 560 pixels remain, and 560 ÷ 3 ≈ 186.67 per `fr`. (Real browsers also respect each item's minimum content size, so an item holding a long unbreakable word can end up wider than this simple sum says.)

## Common mistakes

- Choosing heading levels for their size instead of their place in the outline, or using several `<h1>` elements for decoration.
- Building buttons and links out of `<div>` elements, which breaks keyboard and screen-reader use.
- Leaving out `alt` text, or writing useless alt text such as "image" or the file name.
- Forgetting the viewport meta tag, so the page looks tiny on phones whatever the CSS says.
- Being surprised that a 300px box is wider than 300px; use `box-sizing: border-box`.
- Fighting specificity with ids and `!important` until no rule can be overridden.
- Using fixed pixel widths everywhere, so the layout overflows on small screens.
- Removing the focus outline (`outline: none`) without giving any other visible focus style.

## Key terms

- **element**: a piece of an HTML document, usually written as a start tag, content and an end tag.
- **attribute**: extra information in a start tag, such as `href` or `alt`.
- **DOM**: the tree of elements that the browser builds from the HTML.
- **semantic HTML**: using elements that describe the meaning of content, such as `<nav>` and `<article>`.
- **accessibility**: making a site usable by people with a wide range of abilities.
- **WCAG**: the Web Content Accessibility Guidelines published by the W3C.
- **selector**: the part of a CSS rule that chooses which elements it applies to.
- **cascade**: the process that decides which of several conflicting CSS declarations wins.
- **specificity**: a score (ids, classes, types) used by the cascade to rank selectors.
- **box model**: the content, padding, border and margin that make up every element's box.
- **flexbox**: a CSS layout system for arranging items in one dimension.
- **grid**: a CSS layout system for arranging items in rows and columns.
- **media query**: a CSS condition, such as a minimum screen width, under which rules apply.
- **responsive design**: building one page that adapts to different screen sizes.

## Check yourself

1. What is the difference between the `<head>` and the `<body>` of a page?
Answer: the head holds information about the page (title, encoding, links to style sheets) that is not shown as content; the body holds everything the user sees.

2. Why is `<button>` better than a `<div>` styled to look like a button?
Answer: a real button can be reached with the Tab key, pressed with Enter or Space, and is announced as a button by screen readers; a div does none of this without extra work.

3. What `alt` text should a purely decorative swirl image have?
Answer: an empty one, `alt=""`, so that screen readers skip it.

4. Which wins for the same element and property: `ul li a` or `.menu-link`?
Answer: `.menu-link`, with specificity (0,1,0), beats `ul li a`, which is (0,0,3), because the class column is compared before the type column.

5. A box has `width: 200px`, `padding: 10px` and `border: 2px`. How wide is it on screen with `content-box`, and with `border-box`?
Answer: 200 + 20 + 4 = 224 pixels with content-box; exactly 200 pixels with border-box.

6. Would you use flexbox or grid for a row of four buttons in a toolbar, and for a photo gallery that has both rows and columns?
Answer: flexbox for the toolbar (one dimension); grid for the gallery (two dimensions).

7. What does "mobile-first" mean in responsive CSS?
Answer: you write the layout for small screens first, then use `min-width` media queries to add more complex layouts as the screen gets wider.

## Sources and further reading
- [MDN Web Docs](https://developer.mozilla.org): the "Learn web development" modules on HTML, CSS styling basics, CSS layout (flexbox, grid, responsive design) and accessibility, and the reference pages on specificity and the box model.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "HTML", "CSS", "Web Content Accessibility Guidelines" and "Responsive web design".
- [Wikibooks](https://en.wikibooks.org): the "HyperText Markup Language" and "Cascading Style Sheets" books.
- [MIT OpenCourseWare](https://ocw.mit.edu): user interface design and web programming course materials.
