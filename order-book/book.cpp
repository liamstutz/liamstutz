#include <algorithm>
#include <iostream>
#include <list>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>

struct Order { int id, qty; };
using Queue = std::list<Order>;
struct Handle { char side; int price; Queue::iterator pos; };

class Book {
    std::map<int, Queue, std::greater<int>> bids;
    std::map<int, Queue> asks;
    std::unordered_map<int, Handle> live;

    template<class Levels>
    void sweep(Levels& levels, int id, int limit, int& remaining, char side) {
        while (remaining && !levels.empty()) {
            auto best = levels.begin();
            int price = best->first;
            if (side == 'B' ? price > limit : price < limit) break;
            auto& queue = best->second;
            auto& maker = queue.front();
            int amount = std::min(remaining, maker.qty);
            std::cout << "TRADE " << maker.id << ' ' << id << ' '
                      << price << ' ' << amount << '\n';
            remaining -= amount;
            maker.qty -= amount;
            if (!maker.qty) {
                live.erase(maker.id);
                queue.pop_front();
                if (queue.empty()) levels.erase(best);
            }
        }
    }

public:
    void submit(char side, int id, int price, int qty) {
        if ((side != 'B' && side != 'S') || live.count(id) ||
            id <= 0 || price <= 0 || qty <= 0)
            throw std::invalid_argument("invalid order or duplicate live ID");
        if (side == 'B') sweep(asks, id, price, qty, side);
        else sweep(bids, id, price, qty, side);
        if (qty) {
            auto& queue = side == 'B' ? bids[price] : asks[price];
            live.emplace(id, Handle{side, price, queue.insert(queue.end(), {id, qty})});
        }
    }

    void cancel(int id) {
        auto it = live.find(id);
        if (it == live.end()) throw std::invalid_argument("unknown ID");
        auto [side, price, pos] = it->second;
        auto remove = [&](auto& levels) {
            auto level = levels.find(price);
            level->second.erase(pos);
            if (level->second.empty()) levels.erase(level);
        };
        if (side == 'B') remove(bids);
        else remove(asks);
        live.erase(it);
    }

    void quote() const {
        std::cout << "BBO " << (bids.empty() ? 0 : bids.begin()->first)
                  << ' ' << (asks.empty() ? 0 : asks.begin()->first) << '\n';
    }
};

int main() {
    Book book;
    std::string line, extra;
    int n = 0;
    while (std::getline(std::cin, line)) {
        ++n;
        std::istringstream row(line);
        char side;
        int id, price, qty;
        try {
            if (!(row >> side >> id)) throw std::invalid_argument("bad event");
            if (side == 'C') {
                if (row >> extra) throw std::invalid_argument("bad cancel");
                book.cancel(id);
            } else {
                if (!(row >> price >> qty) || row >> extra)
                    throw std::invalid_argument("bad limit");
                book.submit(side, id, price, qty);
            }
            book.quote();
        } catch (const std::invalid_argument& e) {
            std::cerr << "line " << n << ": " << e.what() << '\n';
            return 1;
        }
    }
}
