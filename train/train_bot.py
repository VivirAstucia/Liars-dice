#!/usr/bin/env python3

from tools import main as run_bot
from train import CALL, get_action_idx, get_average, legal_moves, load_weights, max_quantity


def main():
    path = "train/weights.json"
    infinity = float("inf")
    try:
        weights = load_weights(path)
    except FileNotFoundError:
        raise SystemExit(f"Missing {path}. Run python3 train/train.py from the repository root.") from None

    hand = []

    def on_hand(new_hand):
        hand[:] = new_hand

    def make_bid(history):
        last = history[-1] if history else None
        if last is not None and last[0] > max_quantity:
            return "call"
        actions = legal_moves(last)
        if actions == [CALL]:
            return "call"
        row = weights.get((hand[0], *history), []) if len(hand) == 1 else []
        if not isinstance(row, list) or len(row) != len(actions) or not all(
            isinstance(value, (int, float)) and 0 <= value < infinity for value in row
        ) or sum(row) >= infinity:
            row = []
        action = actions[get_action_idx(get_average(row, actions))]
        return "call" if action == CALL else action

    run_bot(make_bid, get_hand=on_hand)


if __name__ == "__main__":
    main()
