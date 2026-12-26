import random
from time import perf_counter_ns
from collections import defaultdict
from itertools import permutations, product
from matplotlib import pyplot as plt

JACK = 0
QUEEN = 1
KING = 2
DECK = [JACK, QUEEN, KING]

PASS = 3
CALL = 4

def get_player_action(player_strategy:list[float]):
    x = random.random()
    if x < player_strategy[0]: return 3
    return 4

def get_player_strategy(player_regret:list[float]):
    pos_regret = [max(v, 0) for v in player_regret]
    if (tot_pos_regret := sum(pos_regret)) > 0:
        return [v / tot_pos_regret for v in pos_regret]
    return [0.5, 0.5]

def get_result(hand, history, player):
    if len(history)<=1: return 0

    multiplier = 1 if player == 0 else -1
    higher = 1 if hand[0] > hand[1] else -1
    if history[-1] == history[-2]:
        if history[-1] == CALL:
            return 2*multiplier*higher

        if history[-1] == PASS:
            return multiplier*higher

    if history[-2] == CALL and history[-1] == PASS:
        return 1 if player == len(history)%2 else -1

    return 0

def cfr(hand, history, player, cumm_regret, cumm_strategy, pi=(1, 1)):
    if (result := get_result(hand, history, player)):
        return result

    view = (hand[player], *history)
    regret_row = cumm_regret[view]
    strategy_row = cumm_strategy[view]
    player_strategy = get_player_strategy(regret_row)

    action_payoffs = []
    for i, (action, p) in enumerate(zip((PASS, CALL), player_strategy)):
        strategy_row[i] += pi[player]*p
        reach = pi[player]*p
        new_pi = (pi[0], reach) if player else (reach, pi[1])
        action_payoffs.append(-cfr(hand, (*history, action), player^1, cumm_regret, cumm_strategy, new_pi))

    payoff = sum(x*y for x, y in zip(player_strategy, action_payoffs))
    for i, action_payoff in enumerate(action_payoffs):
        regret_row[i] += pi[player^1]*(action_payoff - payoff)
    return payoff


def cfr2(hand, history, player, traverser, cumm_regret, cumm_strategy, regret_delta, t, pi=(1, 1)):
    if (result := get_result(hand, history, player)):
        return result

    view = (hand[player], *history)
    player_strategy = get_player_strategy(cumm_regret[view])

    action_payoffs = []
    for i, (action, p) in enumerate(zip((PASS, CALL), player_strategy)):
        if player == traverser:
            cumm_strategy[view][i] += t*pi[player]*p
        reach = pi[player]*p
        new_pi = (pi[0], reach) if player else (reach, pi[1])
        action_payoffs.append(-cfr2(hand, (*history, action), player^1, traverser,
                                    cumm_regret, cumm_strategy, regret_delta, t, new_pi))

    payoff = sum(x*y for x, y in zip(player_strategy, action_payoffs))
    if player == traverser:
        for i, action_payoff in enumerate(action_payoffs):
            regret_delta[view][i] += pi[player^1]*(action_payoff - payoff)
    return payoff


def train(iterations=None, on_step = None, use_cfr2=False, seconds=None):
    if iterations is None and seconds is None:
        raise ValueError('training needs an iteration or time limit')
    cumm_regret: defaultdict[tuple, list[float]] = defaultdict(lambda: [0, 0])
    cumm_strategy = defaultdict(lambda: [0, 0])
    deals = tuple(permutations(DECK, 2))
    deadline = perf_counter_ns() + int(seconds*10**9) if seconds is not None else None
    t = 0

    while iterations is None or t < iterations:
        if deadline is not None and perf_counter_ns() >= deadline: break
        if use_cfr2:
            regret_delta = defaultdict(lambda: [0, 0])
            for hand in deals:
                cfr2(hand, (), 0, t%2, cumm_regret, cumm_strategy, regret_delta, t+1)
            for view, delta in regret_delta.items():
                for i, regret in enumerate(delta):
                    cumm_regret[view][i] = max(0, cumm_regret[view][i] + regret/len(deals))
        else:
            cfr(random.choice(deals), (), 0, cumm_regret, cumm_strategy)
        if on_step is not None:
            if deadline is None:
                on_step(t, cumm_strategy)
            else:
                start = perf_counter_ns()
                on_step(t, cumm_strategy)
                deadline += perf_counter_ns() - start
        t += 1

    return dict(cumm_strategy)

def game(computer, human_no):
    random.shuffle(DECK)
    hand = DECK[:2]
    history = ()
    curr_player = 0

    while True:
        view = (hand[curr_player], *history)
        if curr_player == human_no:
            print(f"{view=}")
            move = int(input("Enter move (4 for call, 3 for pass): "))
            assert move in [3, 4]

            history = (*history, move)

        else:
            player_strategy = get_player_strategy(computer[view])
            move = get_player_action(player_strategy)
            history = (*history, move)

        if (result := get_result(hand, history, curr_player)):
            result *= 1 if curr_player == 0 else -1
            print(f"{hand=}, {history=}")
            print(f"Player0: {result}, Player1: {-result}")
            break
        curr_player ^= 1

def nash_conv(cumm_strategy):
    deals = tuple(permutations(DECK, 2))

    def dfs(hand, history, player, br_player, policy):
        if (result := get_result(hand, history, player)):
            return result

        view = (hand[player], *history)
        if player == br_player:
            return -dfs(hand, (*history, policy[view]), player^1, br_player, policy)

        strategy = get_player_strategy(cumm_strategy.get(view, [0, 0]))
        return -sum(
            probability * dfs(hand, (*history, action), player^1, br_player, policy)
            for action, probability in zip((PASS, CALL), strategy)
        )

    def best_response(br_player, histories):
        views = [(card, *history) for card in DECK for history in histories]
        sign = 1 if br_player == 0 else -1
        best = float('-inf')
        for actions in product((PASS, CALL), repeat=len(views)):
            policy = dict(zip(views, actions))
            value = sign * sum(dfs(hand, (), 0, br_player, policy) for hand in deals)
            best = max(best, value)
        return best / len(deals)

    return best_response(0, ((), (PASS, CALL))) + best_response(1, ((PASS,), (CALL,)))

def game_value(cumm_strategy):
    deals = tuple(permutations(DECK, 2))

    def dfs(hand, history, player, policy):
        if (result := get_result(hand, history, player)):
            return result

        view = (hand[player], *history)
        strategy = get_player_strategy(cumm_strategy.get(view, [0, 0]))
        return -sum(
            probability * dfs(hand, (*history, action), player^1, policy)
            for action, probability in zip((PASS, CALL), strategy)
        )

    return sum(dfs(hand, (), 0, cumm_strategy) for hand in deals) / len(deals)

def plot_convergence_rate(seconds=60):
    _, ax = plt.subplots()
    for use_cfr2, label in ((False, 'CFR'), (True, 'CFR+')):
        x, y = [], []
        iteration, next_sample = 0, 1

        def on_step(i, cumm_strategy):
            nonlocal iteration, next_sample
            iteration = i+1
            if iteration == next_sample:
                x.append(iteration)
                y.append(nash_conv(cumm_strategy)/2)
                next_sample = iteration+1 if iteration < 100 else max(iteration+1, int(iteration*1.02))

        cumm_strategy = train(on_step=on_step, use_cfr2=use_cfr2, seconds=seconds)
        if iteration and iteration != x[-1]:
            x.append(iteration)
            y.append(nash_conv(cumm_strategy)/2)
        ax.plot(x, y, label=label)
    ax.legend(); ax.set_xlabel('iterations'); ax.set_ylabel('exploitability')
    ax.set_xscale('log'); ax.set_yscale('log')
    plt.savefig('trials/kuhn_poker_nash_conv.png')
    plt.show()


if __name__ == '__main__':
    plot_convergence_rate()
