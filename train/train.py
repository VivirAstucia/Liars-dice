import random
from collections import defaultdict
from functools import cache
import json

max_quantity = 2
FACES = tuple(range(1, 7))
CALL = (0, 0)

def outranks(pv, nxt):
    pq, pf = pv
    q, f = nxt
    if pf == 1 and f != 1: return pq * 2 < q
    if pf != 1 and f == 1: return pq < q * 2
    return q > pq or (q == pq and f > pf)
def legal_bids(last, quantity=None):
    quantity = quantity or max_quantity

    if last is None:
        return [(q, f) for q in range(1, quantity+1) for f in range(2, 7)]
    return [(q, f) for q in range(1, quantity+1) for f in range(1, 7) if outranks(last, (q, f))]

@cache
def cached_moves(last, quantity):
    bids = legal_bids(last, quantity)
    if last is not None:
        bids.append(CALL)
    return tuple(bids)

def legal_moves(last):
    return list(cached_moves(last, max_quantity))

def calc_quantity(face, pool):
    cnt_1 = pool.count(1)
    if face == 1: return cnt_1
    return pool.count(face) + cnt_1

def caller_wins(dice, last_bid):
    q, f = last_bid
    return calc_quantity(f, dice) < q

def get_row(table, view, n):
    row = table[view]
    if not row:
        row.extend( [0]*n)
    return row

def get_strategy(cumm_regret, actions):
    pos_regret = [max(x, 0) for x in cumm_regret]
    if (tot_pos_regret := sum(pos_regret)) > 0:
        return [x/tot_pos_regret for x in pos_regret]
    return [1/len(actions)]*len(actions)

def get_average(strategy_sum, actions):
    if (tot := sum(strategy_sum)) > 0:
        return [x/tot for x in strategy_sum]
    return [1/len(actions)]*len(actions)

def get_action_idx(strategy):
    x = random.random()
    acc = 0
    for i, p in enumerate(strategy):
        if (acc := acc+p) > x: return i
    return len(strategy) - 1

def cfr(pool, traverser, cumm_regret, cumm_strategy, regret_delta, weight):
    def traverse(pool, history, own_reach, opponent_reach):
        mover = len(history)%2
        last = history[-1] if history else None
        actions = cached_moves(last, max_quantity)
        view = (pool[mover], *history)
        strategy = get_strategy(get_row(cumm_regret, view, len(actions)), actions)

        action_payoffs = []
        for action, p in zip(actions, strategy):
            if action == CALL:
                action_payoffs.append(1 if caller_wins(pool, last) else -1)
            else:
                action_payoffs.append(-traverse(pool, (*history, action), opponent_reach, own_reach*p))
        payoff = sum(x * y for x, y in zip(strategy, action_payoffs))
        if mover == traverser:
            strategy_row = get_row(cumm_strategy, view, len(actions))
            delta_row = get_row(regret_delta, view, len(actions))
            for i, (p, action_payoff) in enumerate(zip(strategy, action_payoffs)):
                strategy_row[i] += weight * own_reach * p
                delta_row[i] += opponent_reach * (action_payoff - payoff)
        return payoff

    return traverse(pool, (), 1, 1)

def cfr2(pool, history, regret_delta, cumm_regret, cumm_strategy, reach=(1,1)):
    mover = len(history)%2
    last = history[-1] if history else None
    actions = cached_moves(last, max_quantity)
    view = (pool[mover], *history)

    regret_row = get_row(cumm_regret, view, len(actions))
    strategy_row = get_row(cumm_strategy, view, len(actions))
    strategy = get_strategy(regret_row, actions)

    own_reach = reach[mover]
    opponent_reach = reach[1 - mover]
    action_payoffs = []
    for i, (action, p) in enumerate(zip(actions, strategy)):
        strategy_row[i] += own_reach * p
        if action == CALL:
            action_payoffs.append(1 if caller_wins(pool, last) else -1)
        else:
            action_reach = own_reach * p
            next_reach = (opponent_reach, action_reach) if mover else (action_reach, opponent_reach)
            action_payoffs.append(-cfr2(pool, (*history, action), regret_delta, cumm_regret, cumm_strategy, next_reach))
    payoff = sum(x * y for x, y in zip(strategy, action_payoffs))
    delta_row = get_row(regret_delta, view, len(actions))
    for i, action_payoff in enumerate(action_payoffs):
        delta_row[i] += opponent_reach*(action_payoff- payoff)
    return payoff

def train(iterations, full = False):
    cumm_regret = defaultdict(list)
    cumm_strategy = defaultdict(list)

    # try:
    for t in range(iterations):
        regret_delta = defaultdict(list)
        for face1 in FACES:
            for face2 in FACES:
                pool = (face1, face2)
                if not full:cfr2(pool, (), regret_delta, cumm_regret, cumm_strategy)
                else: cfr(pool, t%2, cumm_regret, cumm_strategy, regret_delta, t//2+1)
        for view, delta in regret_delta.items():
            regret_row = cumm_regret[view]
            for i, regret in enumerate(delta):
                updated = regret_row[i] + regret/len(FACES)**2
                regret_row[i] = max(0, updated) if full else updated
        if t%10**3 == 0: print(t)
    # except KeyboardInterrupt:
    #     pass

    return dict(cumm_strategy)

def save_weights(cumm_strategy, path):
    with open(path, "w") as f:
        json.dump({json.dumps(view): row for view, row in cumm_strategy.items()}, f)

def load_weights(path):
    cumm_strategy = defaultdict(list)
    with open(path) as f:
        for view, row in json.load(f).items():
            face, *history = json.loads(view)
            cumm_strategy[(face, *(tuple(bid) for bid in history))] = row
    return cumm_strategy

# def evaluate(cumm_strategy, games=10_000):
#     wins = 0
#     for _ in range(games):
#         pool = [random.randint(1, 6), random.randint(1, 6)]
#         start = random.randint(0, 1)
#         history = ()
#         while True:
#             mover = (start + len(history)) % 2
#             last = history[-1] if history else None
#             actions = legal_moves(last)
#             if mover == 0:
#                 probs = get_average(cumm_strategy.get((pool[0], *history), []), actions)
#                 action = actions[get_action_idx(probs)]
#             else:
#                 action = random.choice(actions)
#             if action == CALL:
#                 if caller_wins(pool, last) == (mover == 0): wins += 1
#                 break
#             history = (*history, action)
#     return wins / games

def nash_conv(cumm_strategy):
    @cache
    def opponent_policies(history):
        actions = cached_moves(history[-1] if history else None, max_quantity)
        return [get_average(cumm_strategy.get((face, *history), ()), actions) for face in FACES]

    def best_response(history, responder, own_die, opponent_reach):
        mover = len(history)%2
        last = history[-1] if history else None
        actions = cached_moves(last, max_quantity)

        def action_value(action, reach):
            if action == CALL:
                return sum(weight*
                           (1 if caller_wins((own_die, face), last) == (mover == responder) else -1)
                           for face, weight in zip(FACES, reach)
                           )
            return best_response((*history, action), responder, own_die, reach)

        if mover == responder:
            return max(action_value(action, opponent_reach) for action in actions)

        policies = opponent_policies(history)
        value = 0
        for i, action in enumerate(actions):
            reach = [weight * policy[i] for weight, policy in zip(opponent_reach, policies)]
            if any(reach):
                value += action_value(action, reach)
        return value

    prior = [1/len(FACES)]*len(FACES)
    return (sum(best_response((), responder, face, prior)
            for responder in (0, 1) for face in FACES))/len(FACES)

def game(cumm_strategy, human_no):
    pool = [random.randint(1, 6), random.randint(1, 6)]
    start = random.randint(0, 1)
    history = ()
    while True:
        mover = (start + len(history)) % 2
        last = history[-1] if history else None
        actions = legal_moves(last)
        if mover == human_no:
            print(f"your die: {pool[human_no]}, last bid: {last}")
            for i, action in enumerate(actions): print(f"  {i}: {action}")
            action = actions[int(input("action: "))]
        else:
            probs = get_average(cumm_strategy.get((pool[mover], *history), []), actions)
            action = actions[get_action_idx(probs)]
            print(f"bot bids {action}" if action != CALL else "bot calls")
        if action == CALL:
            print(f"dice: {pool}")
            print("you win" if caller_wins(pool, last) == (mover == human_no) else "you lose")
            return
        history = (*history, action)

if __name__ == "__main__":
    print('start')
    weights = train(10**6, True)
    # weights = load_weights("train/weights.json")
    # print(f"NashConv: {nash_conv(weights):.6f}")
    save_weights(weights, "train/weights.json")
