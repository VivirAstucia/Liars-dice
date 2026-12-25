#!/usr/bin/env python3

import sys
import tools

hand = []


def show(msg):
    with open("/dev/tty", "a") as tty:
        tty.write(msg + "\n")


def ask(prompt):
    with open("/dev/tty", "a") as tty:
        tty.write(prompt)
        tty.flush()
    with open("/dev/tty", "r") as tty:
        line = tty.readline()
        if not line:
            sys.exit(1)
        return line.strip()


def make_bid(bids_seen):
    history = "\n  ".join(f"bid {q} x {f}" for q, f in bids_seen) or "(no bids yet)"
    show(f"Bids so far:\n  {history}")
    while True:
        dice = ", ".join(map(str, hand)) if hand else "-"
        reply = ask(f"Your dice: {dice}\nYour move (bid <quantity> <face> or call): ")
        tokens = reply.split()
        if tokens == ["call"]:
            if not bids_seen:
                show("Nothing to call yet, make a bid.")
                continue
            return "call"
        if len(tokens) == 3 and tokens[0] == "bid":
            try:
                q, f = int(tokens[1]), int(tokens[2])
            except ValueError:
                show("Use numbers: bid <quantity> <face>")
                continue
            if q < 1 or not 1 <= f <= 6:
                show("Quantity must be at least 1 and face between 1 and 6.")
                continue
            last = bids_seen[-1] if bids_seen else None
            if last is None:
                if f == 1:
                    show("First bid cannot be 1 (it is wild).")
                    continue
            elif not tools.outranks(last, (q, f)):
                show("Bid must outrank the previous bid.")
                continue
            return q, f
        show("Try: bid <quantity> <face> or call")


def on_hand(new_hand):
    global hand
    hand = new_hand
    dice = ", ".join(map(str, hand)) if hand else "-"
    show(f"New round, your dice: {dice}")


def on_status(status):
    show("You are eliminated." if status == "Eliminated" else "You are active.")


def on_result(result):
    outcome = {
        "1": "You won the round.",
        "-1": "You lost the round.",
        "0": "No Change",
    }
    show(outcome.get(result, f"result {result}"))


if __name__ == "__main__":
    tools.main(make_bid, get_hand=on_hand, get_status=on_status, get_result=on_result)
