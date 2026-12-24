import random
import numpy
import matplotlib.pyplot as plt

ROCK = 0
PAPER = 1
SCISSORS = 2

payoff_matrix = [
        [0, -1, 1],
        [1, 0, -1],
        [-1, 1, 0]
        ]

payoff_p1 = lambda p2_move: [x[p2_move] for x in payoff_matrix]
payoff_p2 = lambda p1_move: [-x for x in payoff_matrix[p1_move]]
get_payoff = lambda p1_move, p2_move: payoff_matrix[p1_move][p2_move]

def get_action(strategy) -> int:
    # return numpy.random.choice([ROCK, PAPER, SCISSORS], p=strategy)
    x = random.random()
    if x < strategy[ROCK]: return ROCK
    if x < strategy[ROCK] + strategy[PAPER]: return PAPER
    return SCISSORS

def get_regret(payoff, expected_payoff):
    # assert isinstance(expected_payoff, numpy.ndarray)
    return [x-payoff for x in expected_payoff]

def get_strategy(cumm_regret):
    pos_regret = [max(0, r) for r in cumm_regret]
    if (tot_pos_regret := sum(pos_regret)) > 0:
        return [x/tot_pos_regret for x in pos_regret]
    return [1/3, 1/3, 1/3]

def train(iterations:int, on_step = None):
    cumm_regret1 = [0, 0, 0]
    cumm_regret2 = [0, 0, 0]

    cumm_strategy1 = [0, 0, 0]

    for T in range(1, iterations):
        strategy1 = get_strategy(cumm_regret1)
        strategy2 = get_strategy(cumm_regret2)

        action1 = get_action(strategy1)
        action2 = get_action(strategy2)

        payoff = get_payoff(action1, action2)

        regret1 = get_regret(payoff, payoff_p1(action2))
        regret2 = get_regret(payoff, payoff_p2(action1))

        cumm_regret1 += regret1
        cumm_regret2 += regret2

        cumm_strategy1 += strategy1

        if on_step: on_step(T, cumm_strategy1[ROCK]/T)

    return [x/iterations for x in cumm_strategy1]

def plot_convergence_rate(iterations:int):
    x = numpy.arange(1, iterations)
    z = numpy.zeros(iterations-1)

    def on_step(i, strategy1):
        z[i-1] = strategy1

    train(iterations, on_step)

    z = numpy.abs(z - 1/3)

    # fig, ax = plt.subplots()
    # ax.plot(x, z, label='distance from eq')
    # ax.plot(x, strategies[:, ROCK] - 1/3, label='Rock')
    # ax.plot(x, strategies[:, PAPER] - 1/3, label='Paper')
    # ax.plot(x, strategies[:, SCISSORS] - 1/3, label='Scissors')
    # ax.legend(); ax.set_xlabel('iterations'); ax.set_ylabel('probability')
    # ax.hlines(1/3, xmin=0, xmax=iterations-1, color='black', linestyle='dashed', label='Nash equilibrium')
    # ax.set_xscale('log')
    # plt.show()

    i = 1
    while i < iterations:
        # print(i, z[i-1])
        print(f'{i:6d} {z[i-1]:.6f}')
        i *= 10

import time
start = time.perf_counter_ns()
plot_convergence_rate(10**3)
end = time.perf_counter_ns()
print(f'{(end-start)/1e6:.2f} ms')
