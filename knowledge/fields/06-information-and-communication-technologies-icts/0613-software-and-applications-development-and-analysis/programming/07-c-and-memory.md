---
title: C and memory
subject: 0613/programming
order: 7
levels: [6]
sources: [wikibooks, wikipedia-en]
further_reading: [mit-ocw, sicp]
---
# C and memory

C is a small, fast programming language created by Dennis Ritchie at Bell Labs in the early 1970s to write the Unix operating system. More than fifty years later it is still used for operating system kernels, embedded devices, databases and language interpreters (the standard Python interpreter, CPython, is written in C). Learning C means learning how memory really works: what an address is, where variables live, who gives memory back, and what happens when a program gets this wrong. This lesson covers C's basics, pointers, arrays, the stack and the heap, `malloc` and `free`, undefined behaviour, and why the industry is moving towards memory-safe languages.

## A first look at C

A C program is a set of functions, and execution starts in `main`. Every variable has a **type** fixed when it is declared, and a compiler turns the source into machine code before the program runs. `printf` prints values using **format specifiers**: `%d` for an `int`, `%.2f` for a `double` with two decimals, `%s` for a string, `%zu` for a `size_t` (an unsigned type for sizes), `%p` for a pointer. You build and run a program with commands such as `gcc -std=c11 -Wall -Wextra -o prog prog.c` and `./prog`; the `-Wall -Wextra` flags ask for extra warnings, which you should always read.

C's basic types include `char` (one byte), `int`, `long`, `float` and `double`. The standard sets only minimum sizes; on today's common desktop systems an `int` is 4 bytes, and `sizeof` gives the size of any type or variable. C has no built-in string type, no classes, no exceptions and no garbage collector, which makes it fast and portable and puts much responsibility on the programmer. C is standardised by ISO, in versions known by year: C89/C90, C99, C11, C17 and C23.

## Memory, addresses and pointers

Picture memory as a long row of numbered one-byte boxes. A box's number is its **address**, and a variable such as `int x = 3;` occupies a few consecutive boxes.

A **pointer** is a variable whose value is an address. Two operators work with pointers:

- `&x` ("address of x") gives the address where `x` is stored.
- `*p` follows the address in `p` to the value there. This is called **dereferencing**.

```c
int x = 3;
int *p = &x;   /* p holds the address of x */
*p = 10;       /* changes x through the pointer; x is now 10 */
```

`int *p` reads as "p is a pointer to an int". The type tells the compiler how many bytes to read at the address and how to interpret them.

Pointers are needed because C passes arguments **by value** (a function receives copies), so changing a caller's variable means passing its address (worked example 1). They also let functions share big data without copying it, build linked structures such as lists and trees, and reach hardware registers at fixed addresses in embedded systems.

The value `NULL` means "points to nothing". Dereferencing a null pointer is a bug; on most systems the program is stopped with a "segmentation fault".

## Arrays, pointer arithmetic and strings

An **array** is a fixed number of elements of one type, stored next to each other. `int marks[5];` reserves room for five `int`s, indexed 0 to 4.

In most expressions an array's name **decays** to a pointer to its first element. Adding an integer to a pointer moves it by that many *elements*, not bytes, so `marks + 2` points to `marks[2]`, and `marks[i]` is defined to mean exactly `*(marks + i)`.

Two consequences catch beginners:

1. **No bounds checking.** `marks[7]` on a five-element array compiles and runs, reading or writing whatever memory follows. This is the root of the **buffer overflow**, one of the most exploited kinds of security bug. The 1988 Morris worm used one, and the 2014 Heartbleed bug in OpenSSL was a closely related over-read.
2. **Arrays lose their length when passed to functions.** A parameter written `int values[]` is really a pointer, so `sizeof` inside the function gives the size of a pointer. That is why C functions taking arrays also take a length.

A C **string** is an array of `char` ending with a zero byte, written `'\0'`, so `"memory"` occupies 7 bytes. Functions such as `strlen` walk along until they find the zero; if it is missing, they run on into neighbouring memory. Copying a string into too small an array, for example with `strcpy`, is another classic overflow.

## The stack and the heap

A running C program uses several regions of memory. The two you manage most directly are the stack and the heap.

| | Stack | Heap |
|---|---|---|
| What goes there | local variables, parameters | memory from `malloc`, `calloc`, `realloc` |
| Who frees it | automatic, when the function returns | the programmer, with `free` |
| Size | small, often a few megabytes per thread | can be most of the machine's memory |
| Allocation speed | very fast | slower (a free block must be found) |

Each function call pushes a **stack frame** holding its local variables; when the function returns, the frame is popped and the space reused. So a function must never hand back the address of one of its own locals: that address points into a frame that no longer exists, a **dangling pointer**.

When data must outlive the function that created it, or its size is only known at run time, you use the **heap**:

- `malloc(n)` returns a pointer to `n` uncleared bytes, or `NULL` if no memory is available.
- `calloc(count, size)` gives room for `count` items, filled with zeros.
- `realloc(p, n)` resizes a block, possibly moving it.
- `free(p)` gives the block back.

The idiom `int *a = malloc(n * sizeof *a);` asks for room for `n` of whatever `a` points to, so it stays correct if the type changes.

The rule is strict: **every allocated block must be freed exactly once, and never used after it is freed.** Breaking it gives three classic bugs:

- **Memory leak**: never freeing, so memory use keeps growing; worst in long-running servers.
- **Double free**: freeing a block twice, which can corrupt the allocator's records.
- **Use after free**: touching a block after `free`, when it may belong to something else, possibly controlled by an attacker.

Python, Java and JavaScript instead use a **garbage collector**, which frees heap objects once nothing refers to them. This rules out use-after-free and double free and prevents most leaks (a program can still hold on to data it no longer needs), at some cost in speed and predictability.

## Undefined behaviour

The C standard calls some operations **undefined behaviour (UB)**: the standard places no requirements at all on what happens. Examples:

- reading or writing outside an array;
- dereferencing a null or dangling pointer;
- using memory after `free`, or freeing it twice;
- **signed** integer overflow, such as adding 1 to the largest `int` (unsigned arithmetic, by contrast, is defined to wrap around);
- reading a local variable before giving it a value.

"Undefined" does not mean "crashes". It means *anything* is allowed, and the outcome can change with the compiler, the optimisation level or an unrelated edit. Optimising compilers assume UB never happens and reason from that. If code tests `if (x + 1 < x)` to detect overflow of a signed `x`, the compiler may delete the test, because without UB it can never be true. So a program with UB can pass every test and then fail elsewhere, or be exploited.

Tools help a great deal:

- **Compiler warnings** (`-Wall -Wextra`), turned into errors with `-Werror`.
- **Sanitizers** in GCC and Clang: `-fsanitize=address` (AddressSanitizer) catches out-of-bounds access, use-after-free and leaks while the program runs; `-fsanitize=undefined` catches many other kinds of UB.
- **Valgrind**, which runs a program under close watch to find memory errors and leaks.

## Why memory-safe languages exist

In a **memory-safe** language these bugs cannot happen in ordinary code: out-of-bounds accesses are caught, and memory is never used after being freed. Python, Java, C#, JavaScript, Go and Swift do this mainly with bounds checks and garbage collection. Rust does it without a garbage collector, through compile-time **ownership** rules: each value has one owner, memory is freed when the owner goes out of scope, and the "borrow checker" rejects code that could use a reference after its value is gone, or change data while something else is reading it.

The motivation is evidence from large codebases. In 2019 Microsoft's security response centre reported that about 70% of the vulnerabilities it assigns a CVE identifier each year were memory-safety issues. The Chromium project (the open-source core of Google Chrome) reported that around 70% of the 912 high or critical severity security bugs it analysed, going back to 2015, were memory-safety problems. In 2022 and 2023 security agencies, including the US National Security Agency and CISA with partners in other countries, published guidance urging software makers to plan a move to memory-safe languages.

This does not make C obsolete. Billions of lines of C and C++ run the world's infrastructure and cannot be rewritten quickly, tiny microcontrollers may have nothing else, and safe languages still need small unsafe parts to talk to hardware. The realistic picture is a gradual shift: new components that handle untrusted input, such as network data or images, are increasingly written in memory-safe languages, while existing C is hardened with sanitizers, fuzz testing and safer coding standards.

## Worked examples

All examples were compiled with GCC 13 using `gcc -std=c11 -Wall -Wextra`.

**Example 1: passing by value versus passing a pointer.**

```c
#include <stdio.h>

void swap_wrong(int a, int b) {     /* gets copies */
    int t = a; a = b; b = t;
}

void swap(int *a, int *b) {         /* gets addresses */
    int t = *a; *a = *b; *b = t;
}

int main(void) {
    int x = 3, y = 8;
    swap_wrong(x, y);
    printf("after swap_wrong: x=%d y=%d\n", x, y);
    swap(&x, &y);
    printf("after swap:       x=%d y=%d\n", x, y);

    int *p = &x;
    *p = *p * 10;
    printf("x=%d, *p=%d, p points to x: %d\n", x, *p, p == &x);
    return 0;
}
```

Output:

```
after swap_wrong: x=3 y=8
after swap:       x=8 y=3
x=80, *p=80, p points to x: 1
```

`swap_wrong` swaps its own copies, which vanish when it returns; `swap` changes the originals through their addresses. Then `*p = *p * 10` turns `x` from 8 into 80. A true comparison gives 1.

**Example 2: arrays, `sizeof` and strings.**

```c
#include <stdio.h>

double average(const int *values, size_t n) {   /* the array arrives as a pointer */
    long sum = 0;
    for (size_t i = 0; i < n; i++)
        sum += values[i];                       /* same as *(values + i) */
    return (double)sum / n;
}

int main(void) {
    int marks[5] = {72, 85, 90, 64, 78};
    size_t n = sizeof marks / sizeof marks[0];
    printf("n = %zu\n", n);
    printf("marks[2] = %d, *(marks + 2) = %d\n", marks[2], *(marks + 2));
    printf("average = %.1f\n", average(marks, n));

    char word[] = "memory";
    printf("sizeof word = %zu (6 letters + the '\\0' terminator)\n", sizeof word);
    return 0;
}
```

Output:

```
n = 5
marks[2] = 90, *(marks + 2) = 90
average = 77.8
sizeof word = 7 (6 letters + the '\0' terminator)
```

In `main`, `sizeof marks` is 20 bytes (5 × 4) and `sizeof marks[0]` is 4, so `n` is 5. The sum is 72 + 85 + 90 + 64 + 78 = 389, and 389 / 5 = 77.8. The cast `(double)sum` makes the division floating-point; integer division would drop the fraction. Inside `average` the array is only a pointer, so `n` is passed in.

**Example 3: heap memory with `malloc`, `realloc` and `free`.**

```c
#include <stdio.h>
#include <stdlib.h>

/* Return a new heap array holding the first n squares, or NULL if out of memory. */
int *squares(size_t n) {
    int *a = malloc(n * sizeof *a);
    if (a == NULL)
        return NULL;
    for (size_t i = 0; i < n; i++)
        a[i] = (int)((i + 1) * (i + 1));
    return a;                    /* still valid after we return: it lives on the heap */
}

int main(void) {
    size_t n = 6;
    int *sq = squares(n);
    if (sq == NULL) {
        fprintf(stderr, "out of memory\n");
        return 1;
    }
    for (size_t i = 0; i < n; i++)
        printf("%d%c", sq[i], i + 1 < n ? ' ' : '\n');

    int *bigger = realloc(sq, 2 * n * sizeof *bigger);   /* grow to 12 ints */
    if (bigger == NULL) {
        free(sq);
        return 1;
    }
    sq = bigger;
    for (size_t i = n; i < 2 * n; i++)
        sq[i] = 0;
    printf("last of 12: %d\n", sq[2 * n - 1]);

    free(sq);                    /* give the memory back exactly once */
    sq = NULL;                   /* so it cannot be used by mistake */
    return 0;
}
```

Output:

```
1 4 9 16 25 36
last of 12: 0
```

Every allocation is checked for `NULL`. `realloc`'s result goes into a new variable first: on failure it returns `NULL` but the old block stays allocated, so `sq = realloc(sq, ...)` would leak it. Built again with `-fsanitize=address,undefined`, the program ran cleanly with no leaks reported.

**Example 4: two bugs the tools catch.**

```c
int *make_number(void) {
    int n = 7;          /* lives in make_number's stack frame */
    return &n;          /* BUG: the frame is gone after return */
}
```

GCC warns `function returns address of local variable [-Wreturn-local-addr]`. Using the result is undefined behaviour; with the GCC version we tried, the function actually returned a null pointer.

```c
int *p = malloc(4 * sizeof *p);
if (p == NULL) return 1;
p[0] = 42;
free(p);
printf("%d\n", p[0]);        /* BUG: use after free */
```

GCC 13 warns `pointer 'p' used after 'free'`. Built with `-fsanitize=address`, the program stops there with a report beginning `ERROR: AddressSanitizer: heap-use-after-free`, naming the bad line and where the block was freed. Without the sanitizer it might print 42 and look fine.

## Common mistakes

- Forgetting `&` where a function needs an address, as in `scanf("%d", n)` instead of `scanf("%d", &n)`.
- Writing past the end of an array, often with `i <= n` instead of `i < n`.
- Forgetting the extra byte for a string's `'\0'` terminator.
- Not checking whether `malloc` returned `NULL`.
- Writing `p = realloc(p, size)`, which leaks the old block if `realloc` fails.
- Using memory after freeing it, or freeing it twice; set the pointer to `NULL` after `free`.
- Returning a pointer to a local variable.
- Using `sizeof` on an array parameter and getting the size of a pointer.
- Assuming a program with undefined behaviour is fine because it ran correctly once.

## Key terms

- **address**: the number identifying a location in memory.
- **pointer**: a variable holding an address.
- **dereference**: follow a pointer to the value it points to (`*p`).
- **NULL**: a pointer value meaning "points to nothing".
- **buffer overflow**: writing beyond the end of an array, overwriting other memory.
- **stack**: memory for local variables, freed automatically when a function returns.
- **heap**: memory allocated and freed explicitly at run time.
- **malloc / free**: the C library functions that request and release heap memory.
- **memory leak**: heap memory that is never freed.
- **dangling pointer**: a pointer to memory that is no longer valid.
- **use after free**: accessing heap memory after it has been freed.
- **undefined behaviour**: an operation for which the C standard sets no requirements on the result.
- **sanitizer**: a compiler option adding run-time checks for memory errors and undefined behaviour.
- **memory-safe language**: a language that prevents out-of-bounds and use-after-free errors in ordinary code.
- **ownership**: Rust's compile-time rules deciding when memory is freed and who may access it.

## Check yourself

1. If `int x = 5; int *p = &x; *p = *p + 1;`, what is `x` now?
Answer: 6, because `*p` refers to `x` itself.

2. Why does a C function that should change its caller's variable need a pointer?
Answer: C passes arguments by value, so the function only gets a copy; with the address it can change the original.

3. How many bytes does `char s[] = "cat";` occupy?
Answer: 4: three letters plus the `'\0'` terminator.

4. Give one difference between stack memory and heap memory.
Answer: any of: stack memory is freed automatically on return while heap memory lasts until `free`; the stack is small while the heap is large; stack allocation is faster.

5. What is wrong with `int *a = malloc(10 * sizeof *a); a[10] = 1;`?
Answer: valid indexes are 0 to 9, so `a[10]` writes past the end (a buffer overflow, undefined behaviour); the code also does not check for `NULL`.

6. Why can't you rely on a compiler to "do something sensible" with undefined behaviour?
Answer: the standard places no requirements on such code, and optimisers assume UB never happens, so results vary with compiler and settings and checks may even be removed.

7. Name two ways memory-safe languages prevent the bugs in this lesson.
Answer: any two of: bounds-checked array access, garbage collection, Rust's compile-time ownership and borrow checking.

## Sources and further reading
- [Wikibooks](https://en.wikibooks.org): the "C Programming" book, especially its chapters on pointers, arrays, strings and memory management.
- [MIT OpenCourseWare](https://ocw.mit.edu): the course "Practical Programming in C", and computer systems courses for how memory is laid out.
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "C (programming language)", "Pointer (computer programming)", "Undefined behavior", "Buffer overflow", "Memory safety" and "AddressSanitizer".
- [Abelson and Sussman, Structure and Interpretation of Computer Programs, 2nd ed.](https://mitpress.mit.edu/sites/default/files/sicp/index.html): section 5.3 on storage allocation and garbage collection, for how a language can manage memory automatically.
