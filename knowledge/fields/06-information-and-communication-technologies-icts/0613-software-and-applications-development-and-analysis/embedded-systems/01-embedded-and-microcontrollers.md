---
title: Embedded systems and microcontrollers
subject: 0613/embedded-systems
order: 1
levels: [3, 6]
sources: [wikipedia-en, wikibooks, python-docs]
further_reading: [mit-ocw]
---
# Embedded systems and microcontrollers

Most computers are not laptops or phones but small processors hidden in washing machines, cars, thermostats and traffic lights, each running one program for its whole life. These are **embedded systems**: computers built into a device to control it. This lesson explains what a microcontroller is, how its pins switch things on and off and read buttons, how sensors turn the physical world into numbers, how interrupts let a tiny chip respond quickly, what "real-time" really means, why C is the usual language for small devices, and how to make a battery last for months. All the hardware examples are low-voltage (5 volts or less) and safe for a beginner's bench; the C programs run on an ordinary computer and imitate the hardware.

## What a microcontroller is

A **microcontroller (MCU)** puts a whole small computer on one chip: a processor core, **flash memory** for the program, a little **RAM** for variables, and **peripherals** such as timers, analogue-to-digital converters and serial interfaces. A laptop processor, by contrast, needs separate memory, storage and an operating system.

The ATmega328P chip on the popular Arduino Uno board runs at 16 MHz and has 32 KB of flash and 2 KB of RAM, millions of times less RAM than a typical laptop. Other common families are ARM Cortex-M chips (for example STM32 parts and the RP2040 on the Raspberry Pi Pico) and Espressif's ESP32 with built-in Wi-Fi. They are cheap and frugal.

Many embedded programs run with no operating system (**bare metal**): `main` ends in an endless loop of read inputs, decide, set outputs. Larger designs use a small **real-time operating system (RTOS)**, such as FreeRTOS or Zephyr, to run prioritised tasks.

Programs are **cross-compiled** on a normal computer for the chip's processor and then **flashed** into it, usually over USB.

## GPIO: switching things and reading buttons

**General-purpose input/output (GPIO)** pins are the microcontroller's simplest connection to the world. Each pin can be set as an **output**, driven to a high voltage (logic 1, such as 3.3 V or 5 V depending on the chip) or to 0 V (logic 0), or as an **input** that reports whether the voltage on it is high or low.

Software controls pins through **memory-mapped registers**: special addresses where writing a byte changes the hardware. One 8-bit register may hold the output state of eight pins, one bit each, so turning on one LED means setting one bit without disturbing the other seven, using **bitwise operations**: `reg |= (1u << n)` sets bit n, `reg &= ~(1u << n)` clears it, `reg ^= (1u << n)` toggles it, and `reg & (1u << n)` tests it. A hardware register is declared `volatile`, telling the compiler that its value can change outside the program's normal flow, so every read and write really happens.

Two pieces of electronics matter for safe GPIO use:

- **Current limits.** A pin supplies little current: the ATmega328P's absolute maximum is 40 mA per pin, and about 20 mA or less is wise. An LED always needs a series resistor. With a 5 V pin and a red LED that drops about 2 V, Ohm's law gives R = (5 − 2) / 0.010 A = 300 Ω for 10 mA; the next common value up, 330 Ω, gives about 9 mA. Motors, relays and anything larger need a driver transistor or module, never a bare pin.
- **Pull-up and pull-down resistors.** An input pin connected to nothing "floats" and reads random values. A button is therefore wired so a resistor holds the pin at a known level, high through a **pull-up** or low through a **pull-down**, and pressing the button connects it to the other level. Most MCUs have internal pull-ups that software can switch on. Also check voltage levels: a 5 V signal can damage a 3.3 V chip's input.

Real buttons **bounce**: the metal contacts make and break several times within a few milliseconds of a press. Software **debouncing** accepts a change only after the input has been stable for a short while.

## Sensors and analogue signals

Many sensors produce a voltage that varies with what they measure, such as a light-dependent resistor in a voltage divider or a potentiometer knob. An **analogue-to-digital converter (ADC)** turns that voltage into a number. An n-bit ADC divides the range from 0 V to its **reference voltage** into 2^n steps. A 10-bit ADC with a 5 V reference gives readings 0 to 1023, each step about 5 / 1024 ≈ 4.9 mV, so:

`voltage ≈ reading × Vref / 2^n`

(Some guides divide by 1023 instead; the difference is less than one step.) A **TMP36**-type temperature sensor outputs 500 mV at 0 °C and rises 10 mV per degree, so `temperature in °C = (mV − 500) / 10`, valid over its specified range of −40 to +125 °C.

Digital sensors use serial buses such as **I²C** (two shared wires, addressed devices), **SPI** (faster, more wires) and **UART** (simple serial, also used to talk to a computer). For output, **pulse-width modulation (PWM)** switches a pin on and off rapidly; the fraction of time it is on, the **duty cycle**, sets an LED's apparent brightness or a small motor's speed through a driver.

Programs average noisy readings and check they lie in the sensor's valid range.

## Interrupts

Checking a button over and over in the main loop (**polling**) wastes time and can miss short events. An **interrupt** lets the hardware do the watching: when a chosen event occurs (a pin changes, a timer reaches a count, a byte arrives on the serial port), the processor pauses the main program, runs a short function called an **interrupt service routine (ISR)**, and then resumes exactly where it stopped. The **interrupt vector table** says which ISR handles which event.

Rules for writing ISRs:

- **Keep them short.** Other interrupts may wait meanwhile; let the ISR set a flag and the main loop do the slow work.
- **Declare shared variables `volatile`**, or the compiler may keep a stale copy in a register.
- **Beware of partial updates.** An 8-bit chip reads a 16-bit variable in two steps; an interrupt in between leaves half old, half new. Briefly disabling interrupts around the read fixes this race.

**Timers** are the most used interrupt source: a hardware counter that fires an interrupt at a fixed rate, giving the program a steady heartbeat for sampling sensors or blinking lights.

## Real-time constraints

A **real-time system** is correct only if results arrive on time. Fast is not the same as real-time; what matters is a guaranteed **deadline**.

- **Hard real-time**: missing a deadline is a failure, possibly dangerous. An airbag controller or a motor controller must respond within a fixed time every time.
- **Soft real-time**: a missed deadline lowers quality but is tolerable, like a dropped frame in a video.

Designers care about **worst-case execution time**, not the average, and about **jitter** (timing variation). They use fixed-priority RTOS scheduling and avoid unpredictable operations, such as dynamic memory allocation, in time-critical code. A **watchdog timer** is a safety net: a hardware timer that resets the chip unless the program "feeds" it regularly, so a program stuck in a loop restarts instead of freezing forever.

## C on small devices, and power

**C** dominates embedded programming: it compiles to compact, fast code, reaches registers directly and needs almost no run-time support. C++ and Rust are also used, and MicroPython runs on larger MCUs, good for learning but slower. Habits for a chip with 2 KB of RAM:

- Use fixed-width types from `<stdint.h>` (`uint8_t`, `int16_t`, `uint32_t`) so sizes are exact.
- Prefer integer or **fixed-point** arithmetic (for example, storing tenths of a degree as an integer) on chips with no floating-point hardware, where floating point is slow and makes the program larger.
- Watch for overflow: multiplying two 16-bit values can need 32 bits.
- Avoid `malloc` and deep recursion; allocate memory statically so its use is known at compile time.

**Power** often decides battery designs. Current falls dramatically in **sleep modes**, where the core stops until a timer or pin interrupt wakes it, so a node that wakes briefly each second uses a fraction of the power of one always running. Average current is the time-weighted mix:

`average current = I_active × fraction active + I_sleep × fraction asleep`

Battery life is roughly capacity divided by average current, though real batteries lose some charge on their own and deliver less in the cold, so engineers keep a margin.

**Safety.** Keep hobby projects to low voltages: USB power, AA cells or small battery packs. Never connect a microcontroller project to mains electricity; mains work is dangerous and is governed by local electrical codes and licensed electricians. Do not short battery terminals, and treat lithium cells with care, as damaged or wrongly charged ones can overheat or catch fire; use proper chargers. Unplug power before changing wiring, and check every part's datasheet limits.

## Worked examples

**Example 1: setting bits in a GPIO register.** An ordinary variable stands in for the hardware register.

```c
#include <stdio.h>
#include <stdint.h>

/* On a real chip this would be a fixed hardware address, for example
   #define PORTB (*(volatile uint8_t *)0x25). Here an ordinary variable stands in. */
static volatile uint8_t PORTB = 0x00;

#define LED_PIN    5                      /* the LED is wired to bit 5 */
#define BIT(n)     (1u << (n))

static void show(const char *what) {
    printf("%-22s PORTB = ", what);
    for (int i = 7; i >= 0; i--)
        putchar((PORTB >> i) & 1 ? '1' : '0');
    putchar('\n');
}

int main(void) {
    show("start");
    PORTB |= BIT(LED_PIN);                /* set bit 5: LED on */
    show("set bit 5");
    PORTB |= BIT(0) | BIT(1);             /* set bits 0 and 1 too */
    show("set bits 0 and 1");
    PORTB &= (uint8_t)~BIT(LED_PIN);      /* clear bit 5 only */
    show("clear bit 5");
    PORTB ^= BIT(LED_PIN);                /* toggle bit 5 */
    show("toggle bit 5");
    printf("is bit 1 set? %s\n", (PORTB & BIT(1)) ? "yes" : "no");
    return 0;
}
```

Output:

```
start                  PORTB = 00000000
set bit 5              PORTB = 00100000
set bits 0 and 1       PORTB = 00100011
clear bit 5            PORTB = 00000011
toggle bit 5           PORTB = 00100011
is bit 1 set? yes
```

Only the masked bits change; the other pins are never disturbed.

**Example 2: ADC readings to temperature, with integers only.**

```c
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>

/* 10-bit ADC (readings 0..1023) with a 5000 mV reference.
   A TMP36-style sensor gives 500 mV at 0 degC, plus 10 mV per degC,
   and is specified from -40 to +125 degC (100 mV to 1750 mV). */
#define VREF_MV   5000u
#define ADC_STEPS 1024u

static uint16_t reading_to_mv(uint16_t reading) {
    /* multiply first, in 32 bits, so nothing overflows or rounds away early */
    return (uint16_t)(((uint32_t)reading * VREF_MV) / ADC_STEPS);
}

int main(void) {
    const uint16_t readings[] = {92, 102, 154, 205, 400};
    for (unsigned i = 0; i < sizeof readings / sizeof readings[0]; i++) {
        uint16_t mv = reading_to_mv(readings[i]);
        printf("reading %3u -> %4u mV -> ", (unsigned)readings[i], (unsigned)mv);
        if (mv < 100 || mv > 1750) {
            printf("outside the sensor's range\n");
            continue;
        }
        int tenths = (int)mv - 500;        /* (mV - 500) / 10 degC, kept in tenths */
        printf("%s%d.%d degC\n", tenths < 0 ? "-" : "", abs(tenths) / 10, abs(tenths) % 10);
    }
    return 0;
}
```

Output:

```
reading  92 ->  449 mV -> -5.1 degC
reading 102 ->  498 mV -> -0.2 degC
reading 154 ->  751 mV -> 25.1 degC
reading 205 -> 1000 mV -> 50.0 degC
reading 400 -> 1953 mV -> outside the sensor's range
```

Check reading 154: 154 × 5000 / 1024 = 751.95, truncated to 751 mV; 751 − 500 = 251 tenths, so 25.1 °C. On a chip with 16-bit `int`, 154 × 5000 = 770,000 would overflow without the 32-bit cast. Reading 400 (1953 mV, about 145 °C) is beyond the sensor's range, so it is flagged.

**Example 3: debouncing a button.** The string holds one sample per millisecond, with bounces after the press and the release.

```c
#include <stdio.h>
#include <stdbool.h>

/* A push button sampled once per millisecond. The contacts "bounce"
   for a few milliseconds after each press and release. */
#define STABLE_SAMPLES 4   /* accept a change only after 4 identical samples */

int main(void) {
    const char *raw = "0000101101111111111100101000000000";
    bool state = false;     /* debounced state: false = released */
    int count = 0, presses = 0, naive = 0;
    char last = '0';

    for (int ms = 0; raw[ms] != '\0'; ms++) {
        bool sample = raw[ms] == '1';
        if (raw[ms] == '1' && last == '0') naive++;  /* counts every rising edge */
        last = raw[ms];

        if (sample == state) {
            count = 0;                     /* nothing new: reset the counter */
        } else if (++count >= STABLE_SAMPLES) {
            state = sample;                /* changed for long enough: accept */
            count = 0;
            if (state) presses++;
            printf("t=%2d ms: button %s\n", ms, state ? "pressed" : "released");
        }
    }
    printf("rising edges seen: %d, real presses: %d\n", naive, presses);
    return 0;
}
```

Output:

```
t=12 ms: button pressed
t=28 ms: button released
rising edges seen: 5, real presses: 1
```

Naive code would count five presses. The debouncer accepts the press at 12 ms, once samples 9 to 12 are all 1, and the release at 28 ms.

**Example 4: the interrupt-and-flag pattern.** On Linux or macOS a POSIX signal behaves much like a hardware interrupt.

```c
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <signal.h>

/* On a PC, a POSIX signal is the closest thing to a hardware interrupt:
   it stops the main code, runs a handler, then resumes the main code. */
static volatile sig_atomic_t tick_pending = 0;   /* shared with the "ISR" */

static void timer_isr(int sig) {
    (void)sig;
    tick_pending = 1;          /* keep the handler tiny: just set a flag */
}

int main(void) {
    struct sigaction sa = {0};
    sa.sa_handler = timer_isr;            /* like filling in the interrupt vector */
    sigaction(SIGUSR1, &sa, NULL);
    int ticks_handled = 0;
    for (int loop = 1; loop <= 12; loop++) {
        if (loop % 4 == 0)
            raise(SIGUSR1);    /* stands in for a timer firing every 4th pass */
        if (tick_pending) {    /* the main loop does the real work */
            tick_pending = 0;
            ticks_handled++;
            printf("loop %2d: tick %d handled, reading sensor\n", loop, ticks_handled);
        }
    }
    return 0;
}
```

Output:

```
loop  4: tick 1 handled, reading sensor
loop  8: tick 2 handled, reading sensor
loop 12: tick 3 handled, reading sensor
```

The handler only sets a flag; the main loop clears it and does the slow work.

**Example 5: battery life by hand.** A sensor node draws 20 mA for 10 ms each second and 5 µA (0.005 mA) asleep the rest of the time, from a 2000 mAh battery. Average current = 20 × 0.01 + 0.005 × 0.99 = 0.2 + 0.00495 ≈ 0.205 mA. Life ≈ 2000 / 0.205 ≈ 9,760 hours, about 407 days. If it never slept, 2000 / 20 = 100 hours, about four days.

## Common mistakes

- Driving an LED without a resistor, or a motor straight from a pin.
- Leaving an input pin floating, so it reads random values.
- Forgetting `volatile` on variables shared with an ISR or mapped to hardware.
- Doing slow work, such as printing, inside an interrupt routine.
- Counting raw button edges without debouncing.
- Letting intermediate results overflow in integer arithmetic.
- Treating "fast" as "real-time".

## Key terms

- **embedded system**: a computer built into a device to control it.
- **microcontroller**: a single chip with processor, memory and peripherals.
- **GPIO**: general-purpose pins that software can set high or low or read.
- **pull-up resistor**: a resistor that holds an input high unless something pulls it low.
- **ADC**: a converter that turns a voltage into a number.
- **PWM**: rapid on-off switching whose duty cycle sets an average level.
- **interrupt / ISR**: a hardware event that runs a short handler routine, then resumes the main program.
- **real-time**: correctness that depends on meeting deadlines.
- **watchdog timer**: a timer that resets a stuck system.

## Check yourself

1. What does a microcontroller contain that a desktop processor chip usually does not?
Answer: its program memory (flash), RAM and peripherals such as timers and ADCs on the same chip.

2. Write C to turn on bit 3 of `PORTB` without changing other bits, then to turn it off.
Answer: `PORTB |= (1u << 3);` then `PORTB &= ~(1u << 3);`.

3. A 3.3 V pin drives an LED that drops 2.1 V. What resistor gives about 10 mA?
Answer: R = (3.3 − 2.1) / 0.010 = 120 Ω.

4. A 12-bit ADC with a 3.3 V reference reads 2048. About what voltage is that?
Answer: 2048 × 3.3 / 4096 = 1.65 V.

5. Why should an interrupt service routine be short?
Answer: while it runs the main program, and often other interrupts, wait; long ISRs delay everything and can miss events.

6. Is a video player a hard or soft real-time system, and why?
Answer: soft: a late frame lowers quality but causes no failure.

7. A device averages 0.5 mA from a 1500 mAh battery. Roughly how long will it last?
Answer: 1500 / 0.5 = 3,000 hours, about 125 days, less in practice because of self-discharge and cold.

## Sources and further reading
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Microcontroller", "General-purpose input/output", "Analog-to-digital converter", "Interrupt", "Real-time computing", "Watchdog timer" and "Switch" (for contact bounce).
- [Wikibooks](https://en.wikibooks.org): the books "Embedded Systems" and "C Programming" for registers, interrupts and bitwise operators.
- [MIT OpenCourseWare](https://ocw.mit.edu): introductory electronics and embedded-systems courses with labs on microcontrollers and sensors.
- [Python documentation](https://docs.python.org/3/): the language reference for bitwise operators (`&`, `|`, `^`, `~`, `<<`), handy for checking masks before writing C; MicroPython follows the same syntax.
