# AI coding for developers: the project

The code for the course on [TheSkillSite](https://theskillsite.com). Each lesson that has a task opens this project on a machine of your own, in your browser.

It's a small program for a bike hire shop: bookings, prices and a monthly report. It's plain Python with nothing to install.

```
tasks/01-find-your-way/          each task has its own copy of the program
    TASK.md                      what to do: start here
    hire/                        the program
    tests/                       its tests
    docs/  data/                 the shop's prices, and its bookings
check                            hands a task in: ./check 1
```

To run the tests of a task, go into its folder and type `python3 -m pytest`.

To start a task again from the beginning: `git checkout tasks/02-a-customer-complains`. That throws away what you did in that folder. It leaves new files in place.
