import sys

put = lambda x: print(x, flush=True)

def legal_bids(last):
    bids = []
    for q in range(1, 25):
        for f in range(1, 7):
            bid = (q, f)
            if outranks(last, bid):
                bids.append(bid)
    return bids

def outranks(prev, next):
    pq, pf = prev
    q, f = next
    if pf == 1 and f != 1:
        return pq * 2 < q
    if pf != 1 and f == 1:
        return pq < q * 2
    return q > pq or (q == pq and f > pf)


def main(make_bid, get_pid=None, get_hand=None, get_status=None, get_result=None):
    for line in sys.stdin:
        tokens = line.split()
        if not tokens: continue

        cmd = tokens[0]

        if cmd == "hello":
            if get_pid: get_pid(tokens[1])
            put("ok")

        elif cmd == "hand":
            hand = [int(x) for x in tokens[1].split(",")] if tokens[1] != "-" else []
            if get_hand: get_hand(hand)

        elif cmd == "status":
            # Eleminated or Active
            if get_status: get_status(tokens[1])

        elif cmd == "result":
            if get_result: get_result(tokens[1])

        elif cmd == "bid?":
            bids_seen = []
            if tokens[1] != "-":
                for item in tokens[1].split(","):
                    pid, move = item.split(":", 1)
                    if move == "call": assert False
                    _, q, f = move.split(":")
                    bids_seen.append((int(q), int(f)))
            move = make_bid(bids_seen)
            put(f"bid {move[0]} {move[1]}" if isinstance(move, tuple) else move)

        else: assert False
