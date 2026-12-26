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

def nash_conv(strategy1, strategy2):
    v1 = [sum(get_payoff(i, j) * strategy2[j] for j in range(3)) for i in range(3)]
    v2 = [-sum(get_payoff(i, j) * strategy1[i] for i in range(3)) for j in range(3)]
    return (max(v1) - sum(v1[i] * strategy1[i] for i in range(3)) +
               max(v2) - sum(v2[j] * strategy2[j] for j in range(3)))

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
    cumm_strategy2 = [0, 0, 0]

    for T in range(1, iterations):
        strategy1 = get_strategy(cumm_regret1)
        strategy2 = get_strategy(cumm_regret2)

        action1 = get_action(strategy1)
        action2 = get_action(strategy2)

        payoff = get_payoff(action1, action2)

        regret1 = get_regret(payoff, payoff_p1(action2))
        regret2 = get_regret(payoff, payoff_p2(action1))

        for i in range(3):
            cumm_regret1[i] += regret1[i]
            cumm_regret2[i] += regret2[i]

            cumm_strategy1[i] += strategy1[i]
            cumm_strategy2[i] += strategy2[i]

        if on_step: on_step(T, strategy1, strategy2)

    return [x/iterations for x in cumm_strategy1], [x/iterations for x in cumm_strategy2]

def plot_convergence_rate(iterations:int):
    s1_hist = numpy.zeros((iterations-1, 3))
    s2_hist = numpy.zeros((iterations-1, 3))

    def on_step(i, strategy1, strategy2):
        s1_hist[i-1] = strategy1
        s2_hist[i-1] = strategy2

    train(iterations, on_step)

    def nash_conv_at(i, halfwidth = 3):
        lo = max(0, i//halfwidth - 1)
        hi = min(iterations-1, i*halfwidth)
        if i%10: print(i)
        return nash_conv(s1_hist[lo:hi].mean(axis=0), s2_hist[lo:hi].mean(axis=0))

    fig, ax = plt.subplots()
    x = numpy.unique(numpy.geomspace(1, iterations - 1, num=10000).astype(int))
    ax.plot(x, [nash_conv_at(i) for i in x], label='NashConv')
    ax.legend(); ax.set_xlabel('iterations'); ax.set_ylabel('exploitability')
    ax.set_xscale('log'); ax.set_yscale('log')
    plt.savefig('trials/rps_nash_conv.png')
    plt.show()

    i = 1
    while i < iterations:
        print(f'{i:6d} {nash_conv_at(i):.6f}')
        i *= 10
    print(iteration, nash_conv_at(iterations-1))

if __name__ == '__main__':
    import time
    start = time.perf_counter_ns()
    plot_convergence_rate(10**6)
    end = time.perf_counter_ns()
    print(f'{(end-start)/1e6:.2f} ms')
