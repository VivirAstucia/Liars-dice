#!/usr/bin/env python3

from tools import main, outranks

hand = []


def on_hand(new_hand):
    global hand
    hand[:] = new_hand

def make_bid(bids_seen):
    last = bids_seen[-1] if bids_seen else None

    cnt1 = hand.count(1)
    if last and last[0] == 1 and last[1] != 1 and cnt1:
        return 2, last[1]

    bids = []
    for face in range(1 if last else 2, 7):
        quantity = hand.count(face) + (cnt1 if face != 1 else 0)
        bid = (quantity, face)
        if quantity and (last is None or outranks(last, bid)):
            bids.append(bid)
    if bids:
        return max(bids, key=lambda bid: (bid[0], -bid[1]))
    return "call" if last else (1, 2)

if __name__ == "__main__":
    main(make_bid, get_hand=on_hand)
