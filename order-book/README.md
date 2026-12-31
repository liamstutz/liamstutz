# C++ Matching Engine

Replay limit orders and cancellations. A Python reference model checks every fill and best quote across 5,000 events.

Run from this folder with a C++20 compiler and Python 3.

```sh
g++ -std=c++20 -O2 -Wall -Wextra book.cpp -o book
./book < events.txt
python3 check.py ./book
```

Send B or S followed by positive integer ID, price in ticks and quantity. C takes a live ID. Each TRADE prints maker, taker, price and quantity. BBO prints bid and ask after each event, using zero for an empty side.

In the example, buyer 4 takes two units from seller 2 and four from seller 3 at 101, then one from seller 1 at 102. Cancelling the remaining four units clears the book.

Ordered price maps select the best price. FIFO lists keep stable handles for cancellation. Looking up a live ID takes expected constant time and finding its level costs O(log L) for L levels. Single instrument, single thread, no network or persistence.
