# Task 3: write the rules, then add a feature

An AI tool starts every conversation knowing nothing about your project. It will guess how you like things done, and some guesses will be wrong. A file of rules in the project fixes that: the tool reads it each time.

## Part A: the rules

Look through the project for how things are done here. Then write `AGENTS.md`, for someone who is about to change this code and has never seen it. Say at least:

- how to run the tests,
- how money is kept,
- where the time comes from,
- how the program tells the person at the counter that something is wrong.

Keep it under 60 lines. Every line is read every time, so leave out what anyone can see from the code. Codex reads `AGENTS.md` by itself; Claude Code reads `CLAUDE.md`, which is here already and points to it.

## Part B: vouchers

The owner wants this:

> We're giving out vouchers. They're in `data/vouchers.csv`: a code, how many percent come off, and the last day it can be used.
>
> - `python3 -m hire book C1 "Ines Duarte" "2026-05-04 10:00" "2026-05-06 10:00" --voucher SPRING10` takes the voucher's percentage off the price. `quote` should take `--voucher` too.
> - If that leaves part of a penny, drop it. The customer never pays more than they should.
> - What counts is the day the booking is made, not the day of the hire. The last day itself still counts.
> - People type codes any way they like, so capitals don't matter.
> - If a voucher doesn't exist or is out of date, don't make the booking, and tell the person at the counter what's wrong.
> - Someone who extends a hire they booked with a voucher keeps the percentage for the whole hire, even if the voucher has run out since.
> - A late fee is never reduced.

The bookings already in `data/bookings.json` were made before vouchers existed, and must keep working.

Start a **new** conversation for this part, so that the tool has only your rules to go by. Then look at what it wrote: did it follow them? If not, is the rule missing, or not clear?

```
./check 3
```
