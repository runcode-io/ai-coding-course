# Task 2: a customer complains

This arrived this morning:

> Hello,
>
> On 3 May I hired your cargo bike for 4 days. It was so useful that I asked to keep it for 9 more, and you took £385 in all.
>
> My neighbour Petra had the same bike in June. She booked 14 days at the start and paid £350. So I had it for a day less than her and paid £35 more. How can that be right?
>
> Marta Lindqvist

She's booking 1007, and Petra is 1009. The shop's prices are in `docs/prices.md`. Where the program and that page disagree, the page is right.

Find out why it happened and put it right, so that it can't happen to anyone else, whatever bike they hire and for however long. Then:

```
./check 2
```

## How to go about it

1. **See it happen first.** Repeat Marta's hire with the program before you ask for a fix. `python3 -m hire` lists the commands. The data is in `data/`; `git checkout data` puts it back.
2. Work out by hand what she should have paid.
3. Ask your tool for the cause, not for a fix. Does its explanation account for all of the £35?
4. When it's fixed, do Marta's hire again. Is it the number you worked out?
5. Add tests for what went wrong, in `tests/`. The ones that are there all passed while this was broken. `./check` looks whether yours would have caught it.

You don't need to change the bookings already in `data/`. The shop will pay Marta back by hand.
