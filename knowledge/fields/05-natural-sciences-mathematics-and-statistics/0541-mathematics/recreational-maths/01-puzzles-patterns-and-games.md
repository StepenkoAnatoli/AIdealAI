---
title: Puzzles, patterns and games
subject: 0541/recreational-maths
order: 1
levels: [1, 2, 3]
sources: [wikipedia-simple, wikipedia-en, wikibooks, proofwiki]
---
# Puzzles, patterns and games

People have played with numbers, shapes and games for thousands of years, just for fun. In this lesson you will spot number patterns, build a magic square, solve logic puzzles, make pictures with a tangram, learn how to win a game called Nim, and find out why some famous "mind-reading" tricks always work. Parts marked **For teens** go deeper, showing the algebra and proof behind the fun.

## Number patterns

A pattern is a rule that keeps going. Find the rule and you can predict what comes next.

**Square numbers.** Arrange dots in a square: 1 dot, then 2 by 2 = 4 dots, then 3 by 3 = 9 dots, then 16, 25, 36. The gaps between them are 3, 5, 7, 9, 11: the odd numbers! So

- 1 = 1
- 1 + 3 = 4
- 1 + 3 + 5 = 9
- 1 + 3 + 5 + 7 = 16

Adding the first few odd numbers always gives a square number.

**Triangle numbers.** Stack dots in a triangle: 1, then 1 + 2 = 3, then 1 + 2 + 3 = 6, then 10, 15, 21. Ten-pin bowling uses 10.

**The Fibonacci numbers.** Start with 1 and 1. Each new number is the sum of the two before it: 1, 1, 2, 3, 5, 8, 13, 21, 34, 55. They turn up in the spirals of many sunflowers and pine cones.

**For teens: proving the odd-number pattern.** Checking a few cases is not a proof. The `n`th odd number is `2n - 1`. Picture an `n` by `n` square of dots. Growing it to `(n+1)` by `(n+1)` adds an L-shaped border of `2n + 1` dots, the next odd number. So if the first `n` odd numbers add to `n²`, the first `n + 1` add to `n² + 2n + 1 = (n + 1)²`. Since it is true for `n = 1`, it is true for every `n`. This is a **proof by induction**. Similarly the `n`th triangle number is `n(n + 1)/2`, because two copies make an `n` by `(n + 1)` rectangle.

## Magic squares

A **magic square** is a grid of numbers where every row, every column and both long diagonals add up to the same total, called the **magic total** (or magic constant). The most famous one uses the numbers 1 to 9:

| 4 | 9 | 2 |
|---|---|---|
| 3 | 5 | 7 |
| 8 | 1 | 6 |

Every line makes 15. An old Chinese legend says this square, the **Lo Shu**, appeared on the back of a turtle that came out of a river.

Why 15? The numbers 1 to 9 add to 45, and the three rows share it equally: 45 ÷ 3 = 15.

**Make your own.** For odd-sized squares there is a recipe, the **Siamese method**: put 1 in the middle of the top row; place each next number one step up and one step right, wrapping round the edges; if that cell is full, go one step down instead. On a 3 by 3 grid this gives 8 1 6 / 3 5 7 / 4 9 2, the Lo Shu flipped upside down.

**For teens: the general formula.** An `n` by `n` square uses the numbers 1 to `n²`, whose total is `n²(n² + 1)/2`. Sharing this among `n` rows gives the magic total `n(n² + 1)/2`. For `n = 3` that is 15, for `n = 4` it is 34, and for `n = 5` it is 65. The centre of a 3 by 3 magic square must be 5: the four lines through the centre use every cell once, plus the centre three extra times, so `4 × 15 = 45 + 3 × centre`.

## Logic puzzles

Logic puzzles need no sums, just careful thinking: never accept a step unless it must be true. That is also how mathematicians write proofs.

**The river crossing.** A farmer must take a wolf, a goat and a cabbage across a river. The boat holds the farmer and one thing. Left alone, the wolf eats the goat, and the goat eats the cabbage. This puzzle is about 1,200 years old: it appears in a collection of problems linked to the scholar Alcuin of York. The key idea: the goat is the trouble-maker, so take it first, and do not be afraid to bring it back.

1. Take the goat across.
2. Come back alone.
3. Take the wolf across.
4. Bring the goat back.
5. Take the cabbage across (the wolf and cabbage are safe together).
6. Come back alone and take the goat across.

**Knights and knaves.** On an island, knights always tell the truth and knaves always lie. You meet Ana and Ben. Ana says: "We are both knaves." What are they? If Ana were a knight, her sentence would be true, making her a knave: impossible. So Ana is a knave and her sentence is false, which means at least one of them is a knight. That must be **Ben**.

## Tangrams and symmetry

A **tangram** is a square cut into seven pieces: two large, one medium and two small triangles, a square and a parallelogram. The puzzle came from China and became a craze in Europe and America in the 1800s. Use all seven pieces, without overlapping, to make a cat, a boat or a running person.

Tangrams teach **area**. If the whole square has area 16, the pieces have areas 4, 4, 2, 1, 1, 2 (square) and 2 (parallelogram), which add to 16. So every tangram picture has area 16, however different it looks.

**Symmetry** means a shape looks the same after you do something to it.

- **Line symmetry (reflection):** fold along a line and the two halves match. A butterfly has one line of symmetry. A square has four.
- **Rotational symmetry:** turn the shape part of the way round and it looks the same. A square looks the same after a quarter turn, so it has rotational symmetry of **order 4**. The letter S has order 2 (a half turn), but no line of symmetry.

| Shape | Lines of symmetry | Order of rotation |
|---|---|---|
| Equilateral triangle | 3 | 3 |
| Square | 4 | 4 |
| Parallelogram (not a rectangle or rhombus) | 0 | 2 |

**For teens.** Symmetries can be combined and undone, so they form a **group**, the main object of abstract algebra. A regular `n`-sided polygon has `2n` symmetries: `n` rotations and `n` reflections. Repeating patterns on a flat surface, like wallpaper, come in exactly 17 symmetry types, the "wallpaper groups".

## Games with a winning strategy

Some games have a secret: one player can always win by playing the right way.

**The race to 21.** Two players take turns saying 1, 2 or 3 numbers in order, starting from 1. Whoever says "21" wins. The trick is to work backwards. If you say 17, your friend must say up to 18, 19 or 20, and you can then reach 21. So 17 is a winning number. By the same reasoning, so are 13, 9, 5 and 1. They go up in fours. The first player says "1" and then always finishes on the next number in the list, so the first player can always win.

**Nim.** Put some piles of counters on the table, for example piles of 3, 4 and 5. Players take turns. On your turn you take any number of counters (at least one) from **one** pile. Whoever takes the last counter wins. The American mathematician Charles Bouton published the full solution in 1901.

**For teens: the binary secret of Nim.** Write each pile size in binary (powers of 2):

| Pile | 4s | 2s | 1s |
|---|---|---|---|
| 3 | 0 | 1 | 1 |
| 4 | 1 | 0 | 0 |
| 5 | 1 | 0 | 1 |

If every column has an even number of 1s, the player about to move will lose against perfect play. Here the 2s column has one 1 (odd), so the player to move can win. This column-by-column "odd or even" total is the **nim-sum** (the XOR operation in computing). Always move to a position with nim-sum zero. From a zero position every move makes some column odd; from a non-zero position there is always a move back to zero. So whoever keeps handing over zero positions takes the last counter. In the 1930s Roland Sprague and Patrick Grundy showed, independently, that many other games can be turned into Nim.

## Maths tricks explained

**The 1089 trick.** Ask a friend to choose a three-digit number whose first and last digits are different, such as 732. Reverse it (237) and subtract the smaller from the larger: 732 − 237 = 495. Now reverse the answer (594) and add: 495 + 594 = **1089**. It always comes out to 1089, as long as you keep three digits (write 99 as 099).

**Why?** Call the digits `a`, `b`, `c`, with `a` bigger than `c`. The number is `100a + 10b + c`. Its reverse is `100c + 10b + a`. The difference is `99(a − c)`: one of 099, 198, 297, ..., 891. In each, the outer digits add to 9 and the middle digit is 9, so adding the reverse gives 900 + 180 + 9 = 1089.

**Think of a number.** "Think of a number. Double it. Add 10. Halve it. Take away the number you first thought of. Your answer is 5!" With the number `n`: `2n`, then `2n + 10`, then `n + 5`, then 5. The starting number disappears.

**The Tower of Hanoi.** Three pegs, and a stack of discs that get smaller towards the top. Move the whole stack to another peg, one disc at a time, never putting a bigger disc on a smaller one. With 3 discs it takes 7 moves. The French mathematician Édouard Lucas sold this puzzle in 1883. For `n` discs the least number of moves is `2^n − 1`: to move the biggest disc you must first shift the `n − 1` discs above it, then put them back on top. For 64 discs that is about 1.8 × 10^19 moves: at one move a second, roughly 585 billion years.

## Worked examples

**Example 1: is this a magic square?**

| 2 | 7 | 6 |
|---|---|---|
| 9 | 5 | 1 |
| 4 | 3 | 8 |

1. Rows: 2 + 7 + 6, 9 + 5 + 1 and 4 + 3 + 8 all make 15.
2. Columns: 2 + 9 + 4, 7 + 5 + 3 and 6 + 1 + 8 all make 15.
3. Diagonals: 2 + 5 + 8 = 15 and 6 + 5 + 4 = 15.
4. All eight lines make 15, so yes: it is the Lo Shu reflected, with 5 in the middle.

**Example 2: winning a game of Nim with piles 3, 4, 5.**

1. Write the piles in binary: 3 = 011, 4 = 100, 5 = 101.
2. Count the 1s in each column: 4s column has two, 2s column has one, 1s column has two. The 2s column is odd, so we can win.
3. We need a pile that has a 1 in the 2s column: only the pile of 3 (011). Change it so that every column is even. Changing 011 to 001 does it.
4. So take 2 counters from the pile of 3, leaving piles 1, 4, 5. Check: 001, 100, 101. Each column now has an even number of 1s.
5. Whatever your opponent does next, there is again a move back to "all even".

## Common mistakes

- Checking a pattern for a few numbers and calling it proved. You need a reason.
- In the race to 21, aiming at 21 from the start instead of working backwards from the winning numbers 17, 13, 9, 5, 1.
- Mixing up line and rotational symmetry: a parallelogram usually has no line of symmetry but has rotational symmetry of order 2.
- In the 1089 trick, dropping the zero in 099. You must keep three digits.
- Checking only the rows of a magic square. Columns and diagonals count too.

## Key terms

- **Square number**: a number of dots that make a square, such as 1, 4, 9, 16.
- **Triangle number**: a number of dots that make a triangle, such as 1, 3, 6, 10.
- **Magic square**: a grid where every row, column and main diagonal has the same total.
- **Magic total**: that shared total; `n(n² + 1)/2` for an `n` by `n` square using 1 to `n²`.
- **Line symmetry**: a shape matches itself when folded along a line.
- **Rotational symmetry**: a shape matches itself after a turn of less than a full circle.
- **Winning strategy**: a plan that always wins, whatever the other player does.
- **Nim-sum**: the binary "even or odd in each column" total of Nim piles; zero means the player to move will lose against perfect play.
- **Proof by induction**: showing a statement holds for 1, and that whenever it holds for a number it holds for the next.

## Check yourself

1. What is 1 + 3 + 5 + 7 + 9, and why can you answer quickly?
Answer: 25. It is the sum of the first five odd numbers, which is 5 × 5.

2. What is the magic total of a 4 by 4 magic square using the numbers 1 to 16?
Answer: 34, because the numbers add to 136 and 136 ÷ 4 = 34.

3. In the race to 21, your friend has just said 11. What should you say up to?
Answer: Up to 13 ("12, 13"), a winning number.

4. In Nim, piles of 1, 2 and 3: who wins with perfect play, the player to move or the other player?
Answer: The other player. In binary 01, 10, 11 every column has an even number of 1s, so the nim-sum is zero.

5. Try the 1089 trick with 621. What happens?
Answer: 621 − 126 = 495, then 495 + 594 = 1089.

6. How many moves does the Tower of Hanoi need with 5 discs?
Answer: 2^5 − 1 = 31 moves.

## Sources and further reading
- [Simple English Wikipedia](https://simple.wikipedia.org): short, easy articles "Magic square", "Tangram", "Fibonacci number" and "Tower of Hanoi".
- [English Wikipedia](https://en.wikipedia.org): "Nim", "Lo Shu Square", "Knights and Knaves", "Wolf, goat and cabbage problem" and "Wallpaper group" for teens who want more.
- [Wikibooks](https://en.wikibooks.org): puzzle and recreational mathematics books with more problems to try (check each book's quality).
- [ProofWiki](https://proofwiki.org): proofs of the sum of odd numbers, the triangle number formula and the divisibility rule for 9.
