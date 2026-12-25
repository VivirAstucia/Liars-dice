#!/usr/bin/env python3

import random
import tools

hand = []


def make_bid(bids_seen):
    last = bids_seen[-1] if bids_seen else None
    if last is None:
        return 1, random.choice([2, 3, 4, 5, 6])
    known = {}
    for f in hand:
        known[f] = known.get(f, 0) + 1
    q, f = last
    true_count = known.get(f, 0) + known.get(1, 0) if f != 1 else known.get(1, 0)
    if true_count >= q or q >= 8:
        return "call"
    bids = tools.legal_bids(last)
    if not bids:
        return "call"
    return random.choice(bids)


def on_hand(new_hand):
    global hand
    hand = new_hand


if __name__ == "__main__":
    tools.main(make_bid, get_hand=on_hand)
