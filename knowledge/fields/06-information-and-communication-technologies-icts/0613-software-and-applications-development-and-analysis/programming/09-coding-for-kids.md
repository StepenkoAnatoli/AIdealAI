---
title: Coding for kids
subject: 0613/programming
order: 9
levels: [1, 2]
sources: [python-docs, wikipedia-simple, wikibooks, wikipedia-en]
---
# Coding for kids

A computer is very fast, but it cannot think for itself. It only does what someone tells it, step by step. Telling a computer what to do is called **coding** or **programming**. In this lesson you will learn the big ideas behind every program: instructions, algorithms, doing things in order, repeating things with loops, and making choices. You will also learn how to find and fix mistakes like a detective, write your first small programs in a language called Python, and stay safe when you are online.

## Instructions and algorithms

An **instruction** is one thing to do, like "clap your hands". An **algorithm** is a list of instructions that solves a problem or finishes a job. You already use algorithms every day without calling them that.

A recipe is a good example. Here is an algorithm for making a cheese sandwich:

1. Take two slices of bread.
2. Spread butter on one slice.
3. Put cheese on the butter.
4. Put the other slice on top.

A person can fill in missing details. A computer cannot: if the recipe never says "open the cheese packet", it gets stuck. A computer does exactly what you say, not what you meant.

**Try it with a friend.** Ask a friend to pretend to be a robot. Give spoken instructions to draw a house on paper: "Draw a square. Draw a triangle on top of the square." Your robot friend must do only what you say, nothing more. Did the house come out the way you pictured it? What did you forget to say?

Algorithms are not new. In 1843 the mathematician Ada Lovelace wrote steps for a calculating machine designed by Charles Babbage. Many people call her the first computer programmer, though the machine was never finished.

## Sequence: doing things in order

A **sequence** is a list of steps done one after another, in order. The order matters a lot.

Think about getting dressed. Socks first, then shoes. If you swap the order, you end up with socks on top of your shoes! A computer always follows the steps of a program from the top to the bottom, one at a time, unless you tell it to do something different.

Here is a tiny Python program. Python is a programming language that many children and adults learn first, because it uses short, clear words. It was made by Guido van Rossum and first shared in 1991. It is named after a funny television show, not the snake.

```python
print("Hello! My name is Robo.")
print("I can follow instructions.")
```

`print` tells the computer to show words on the screen. The words go inside quotation marks and round brackets. When you run this program, the computer shows:

```
Hello! My name is Robo.
I can follow instructions.
```

Swap the two lines and the sentences come out in the other order. You decide the order, not the computer.

**Where can you type Python?** Ask an adult to help you install Python from the official Python website. It comes with a program called IDLE where you can try lines straight away.

## Loops: doing things again and again

Imagine you want the computer to say "Hip hip hooray!" a hundred times. Writing the same line a hundred times would be boring, and easy to get wrong.

A **loop** tells the computer to repeat some steps. In real life, a loop is like a song chorus that you sing again and again, or running around a track for four laps.

Here is a countdown for a rocket:

```python
for number in range(10, 0, -1):
    print(number)
print("Blast off!")
```

What does this mean?
- `range(10, 0, -1)` makes the numbers 10, 9, 8, and so on, down to 1. It stops before 0, and the `-1` means "go down by one each time".
- `for number in ...` takes each of those numbers in turn and calls it `number`.
- The line `print(number)` is pushed in a little with spaces. This is called **indenting**. Python repeats every indented line once for each number.
- `print("Blast off!")` is not indented, so it happens only once, after the loop is finished.

The program shows 10, 9, 8, 7, 6, 5, 4, 3, 2, 1 on separate lines and then "Blast off!".

A computer can repeat a step millions of times without getting tired or bored.

## Choices: if this, then that

Sometimes a program needs to decide what to do. In real life you do this all the time: if it is raining, take an umbrella; otherwise, wear a hat. In coding this is called a **choice** or a **condition**.

```python
weather = input("Is it raining? Type yes or no: ")
if weather == "yes":
    print("Take an umbrella!")
else:
    print("Wear a hat and enjoy the sun!")
```

Step by step:
- `input(...)` shows a question and waits for you to type an answer. Whatever you type is kept in a box with the label `weather`. A labelled box like this is called a **variable**.
- `if weather == "yes":` checks whether the answer is exactly "yes". Two equals signs `==` mean "is it the same as?". One equals sign `=` means "put this into the box".
- If the check is true, the computer does the indented line under `if`. If not, it does the indented line under `else`.

Try typing "Yes" with a capital Y. The computer says "Wear a hat"! To a computer, "Yes" and "yes" are different words. Can you think of how to fix that? (One way: change the check to `weather == "yes" or weather == "Yes"`.)

## Putting it together: a guessing game

Real programs mix sequences, loops and choices. Here is a small game. The computer picks a secret number from 1 to 10 and you try to guess it.

```python
import random

secret = random.randint(1, 10)
guess = 0
while guess != secret:
    guess = int(input("Guess my number from 1 to 10: "))
    if guess < secret:
        print("Too low! Try again.")
    elif guess > secret:
        print("Too high! Try again.")
print("You got it! The number was", secret)
```

New ideas in this program:
- `import random` lets the program use Python's tools for random numbers. `random.randint(1, 10)` picks a whole number from 1 to 10, like rolling a ten-sided dice.
- `while guess != secret:` is a different kind of loop. It keeps going *while* something is true. `!=` means "is not the same as". So the loop keeps asking until your guess is right.
- `int(...)` turns the letters you typed, like "7", into a real number 7 that can be compared.
- `elif` means "else if": another check to try when the first one was false.

**A clever trick.** Always guess the middle of the numbers that are left, and you never need more than 4 guesses for 1 to 10. Guess 5 first. If it says "too high", the answer is 1 to 4, so guess 2 or 3 next. Each guess throws away about half of the numbers. This is called a **binary search**, one of the most famous algorithms.

## Debugging: being a code detective

Everyone who writes programs makes mistakes, even experts. A mistake in a program is called a **bug**, and finding and fixing it is called **debugging**. There is a famous story: in 1947, people working with the computer scientist Grace Hopper found a real moth stuck inside a big computer. They taped it into their notebook as the "first actual case of bug being found". People had already used the word "bug" for faults before then, but the story made it famous.

Debugging is detective work. A good detective:

1. **Looks at the clues.** What did the program do? What did you want it to do? Read any error message carefully.
2. **Makes a guess.** "Maybe the loop stops too early."
3. **Tests the guess.** Change one small thing and run the program again.
4. **Does not give up.** Each test, even a wrong guess, teaches you something.

There are two main kinds of bugs.

**Typing bugs.** Python cannot understand the line at all. This line forgets the closing quotation mark:

```python
print("Hello)
```

Python stops and shows a message that includes `SyntaxError` and points at the problem. "Syntax" means the rules for writing the language, like spelling and punctuation rules in English. Add the missing `"` and it works.

**Thinking bugs.** The program runs, but does the wrong thing. This program is meant to count from 1 to 10:

```python
for n in range(1, 10):
    print(n)
```

It only shows 1 to 9! The clue: `range` stops *before* its last number. The fix is `range(1, 11)`. Thinking bugs are harder to find, because the computer does not warn you. You must check the answer yourself.

A great trick is **explaining your code out loud**, line by line, to a friend or a toy. Often you spot the mistake while you explain.

## Staying safe online

When you learn to code, you might use websites, videos and online communities. The internet is a wonderful place to learn, but you need to stay safe, just like when you cross a road.

- **Keep personal information private.** Do not share your full name, home address, school, phone number or photos of yourself with people you do not know.
- **Keep passwords secret.** Only share them with a parent or carer. A strong password is long, for example three or four random words joined together.
- **Ask before you download.** Some programs and files can harm a computer. Check with a trusted adult before you download or install anything.
- **Be careful with strangers.** People online are not always who they say they are. Never agree to meet someone you met online.
- **Be kind.** Treat people online the way you want to be treated.
- **Tell someone.** If something online makes you feel worried, scared or uncomfortable, stop and tell a trusted adult straight away. You will not be in trouble for telling.

Code you copy from the internet can contain mistakes or tricks. Try to understand each line, and ask an adult, before you run it.

## Worked examples

**Example 1: A recipe as code.** Turn the sandwich recipe into a program.

```python
steps = ["Take two slices of bread", "Spread the butter", "Add the cheese", "Put the slices together"]
for step in steps:
    print(step)
print("Your sandwich is ready!")
```

1. `steps` is a **list**: a variable that holds several things in order, inside square brackets.
2. The `for` loop takes each step in turn and prints it. This is a sequence and a loop working together.
3. After the loop, the program prints "Your sandwich is ready!" once.
4. Change the order of the steps and run it again. They come out in the new order, even if it makes no sense. The computer does not know about sandwiches!

**Example 2: The 3 times table.**

```python
for n in range(1, 11):
    print(n, "x 3 =", n * 3)
```

1. `range(1, 11)` gives the numbers 1 to 10 (it stops before 11).
2. In Python, `*` means "times".
3. For n = 1 the computer shows `1 x 3 = 3`. For n = 7 it works out 7 × 3 = 21 and shows `7 x 3 = 21`. The last line is `10 x 3 = 30`.
4. Change the 3 to a 7 in both places, and you have the 7 times table. One small change, ten new answers.

**Example 3: Catching a bug.** Maya wants her program to say "Well done!" when her score is 10 or more:

```python
score = 10
if score > 10:
    print("Well done!")
```

Nothing appears. Let's be detectives.
1. Clue: the score is exactly 10, and nothing was printed.
2. Guess: `>` means "more than", so 10 is not more than 10. The check is false.
3. Test: change it to `score >= 10`, which means "10 or more".
4. Run again: "Well done!" appears. Bug fixed.

## Common mistakes

- Forgetting a quotation mark or a bracket, which gives a `SyntaxError`.
- Not indenting the lines inside a loop or an `if`, or indenting them by different amounts.
- Mixing up `=` (put into a box) and `==` (are these the same?).
- Forgetting that `range(1, 10)` stops at 9, not 10.
- Forgetting that the computer treats "Yes" and "yes" as different.
- Sharing personal information or passwords online.

## Key terms

- **Algorithm**: a list of steps that solves a problem, like a recipe.
- **Program**: an algorithm written in a language a computer can follow.
- **Sequence**: steps done one after another, in order.
- **Loop**: an instruction to repeat some steps.
- **Condition**: a check that is either true or false, used to make a choice with `if`.
- **Variable**: a labelled box that stores a value, such as a word or a number.
- **Bug**: a mistake in a program.
- **Debugging**: finding and fixing bugs.
- **Binary search**: finding something by checking the middle and throwing away half each time.

## Check yourself

1. What is an algorithm? Give an example from everyday life.
Answer: A list of steps that solves a problem or does a job, for example a recipe, or the steps for brushing your teeth.

2. Why does the order of steps in a program matter?
Answer: The computer follows the steps from top to bottom exactly as written, so a different order can give a different or wrong result, like putting shoes on before socks.

3. What numbers does `range(1, 6)` give?
Answer: 1, 2, 3, 4 and 5. It stops before 6.

4. What is the difference between `=` and `==` in Python?
Answer: `=` puts a value into a variable; `==` checks whether two things are the same.

5. A program prints 1 to 9, but you wanted 1 to 10. What kind of bug is it, and how could you fix it?
Answer: A thinking bug. Change `range(1, 10)` to `range(1, 11)`.

6. In the guessing game for numbers 1 to 10, what is a good first guess, and why?
Answer: 5, the middle. Whatever the answer, it throws away about half of the numbers.

7. Someone you met in an online game asks for your home address. What should you do?
Answer: Do not share it, and tell a trusted adult.

## Sources and further reading

- [Python documentation](https://docs.python.org/3/): the official Python tutorial, for when you are ready to read more with an adult's help.
- [Simple English Wikipedia (parquet, 2023-11-01)](https://simple.wikipedia.org): easy articles called "Algorithm", "Computer programming", "Python (programming language)" and "Ada Lovelace".
- [Wikibooks](https://en.wikibooks.org): the free book "Non-Programmer's Tutorial for Python 3" goes step by step from your first program.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): the articles "Grace Hopper", "Software bug" and "Binary search" for older readers.
