---
title: Reinforcement learning
subject: 0613/reinforcement-learning
order: 1
levels: [6, 7, 8]
sources: [d2l, wikipedia-en, python-docs]
further_reading: [arxiv]
---
# Reinforcement learning

Reinforcement learning (RL) is learning by trial and error: an agent acts, sees what happens, receives rewards, and gradually learns which actions lead to the most reward over time. It produced a backgammon program of expert strength and a Go program that beat a world champion, it is used to control robots, and it is one of the stages that turns a pretrained language model into a helpful assistant. This lesson covers Markov decision processes, the Bellman equations, Q-learning with a runnable example, policy gradients, exploration, RL from human feedback, open problems and research practice. It assumes the artificial-intelligence lessons on machine learning and neural networks.

## The reinforcement learning problem

At each time step t the **agent** observes a **state** sₜ, chooses an **action** aₜ, and the **environment** returns a **reward** rₜ₊₁ and a new state sₜ₊₁. The agent's goal is to maximise the **return**, the total discounted reward from now on:

`Gₜ = rₜ₊₁ + γ rₜ₊₂ + γ² rₜ₊₃ + …`

The **discount factor** γ, between 0 and 1, makes rewards sooner worth more than rewards later and keeps the sum finite in tasks that never end. With γ = 0.9, a reward of 1 three steps away is worth 0.9² = 0.81 now (the first reward is not discounted).

RL differs from supervised learning in three ways. Nobody gives the right action, only a reward. Rewards can be **delayed**, so the agent must work out which earlier actions deserve credit (the **credit assignment** problem). And its own actions decide what data it sees, so it must balance **exploring** against **exploiting** what it knows.

## Markov decision processes

The standard model is a **Markov decision process (MDP)**: a set of states S, a set of actions A, transition probabilities P(s′ | s, a), a reward function R(s, a, s′) and a discount γ. The **Markov property** says the next state depends only on the current state and action, not on the earlier history; if it does not hold for raw observations, the state must be enriched (for example by stacking recent frames) or the problem treated as partially observable.

A **policy** π(a | s) gives the probability of each action in each state. Two value functions measure how good a policy is:

- the **state value** V^π(s): the expected return starting in s and following π;
- the **action value** Q^π(s, a): the expected return after taking a in s, then following π.

An **optimal policy** π* has the highest value in every state; its values are written V* and Q*. Once Q* is known, acting optimally is easy: in each state choose the action with the largest Q*(s, a).

## Bellman equations and dynamic programming

Richard Bellman's work on dynamic programming in the 1950s gives the key recursion. The value of a state equals the expected immediate reward plus the discounted value of where you land:

`V^π(s) = Σₐ π(a|s) Σₛ′ P(s′|s,a) [R(s,a,s′) + γ V^π(s′)]` (Bellman expectation equation)

`V*(s) = maxₐ Σₛ′ P(s′|s,a) [R(s,a,s′) + γ V*(s′)]` (Bellman optimality equation)

`Q*(s,a) = Σₛ′ P(s′|s,a) [R(s,a,s′) + γ maxₐ′ Q*(s′,a′)]`

When P and R are known, these can be solved by **dynamic programming**:

- **Policy evaluation**: for a fixed π the expectation equation is a linear system; solve it directly or by repeated substitution.
- **Value iteration**: start from any V and repeatedly apply the optimality equation as an update to every state. For γ < 1 the update is a **contraction**: each sweep shrinks the distance to V* by at least a factor γ, so it converges from any start.
- **Policy iteration**: alternate evaluating the current policy and making it greedy with respect to its values; it converges in a finite number of steps for finite MDPs.

Dynamic programming needs the model and a sweep over every state, which is impossible for chess, Go or a robot. The rest of RL is about learning from **samples** of experience instead, and about **approximating** values or policies with functions such as neural networks.

## Learning from experience: temporal differences and Q-learning

**Monte Carlo** methods average the returns that followed each state over whole episodes: unbiased, but slow and noisy. **Temporal-difference (TD) learning** (Sutton, 1988) updates a guess towards another guess: after one step,

`V(s) ← V(s) + α [r + γ V(s′) − V(s)]`

The bracket is the **TD error**, the surprise between what was predicted and what one step of reality suggests; α is the learning rate. This **bootstrapping** learns online, step by step.

**Q-learning** (Watkins, 1989; convergence proof with Dayan, "Q-learning", Machine Learning, 1992) applies the same idea to the optimality equation for action values:

`Q(s,a) ← Q(s,a) + α [r + γ maxₐ′ Q(s′,a′) − Q(s,a)]`

It is **off-policy**: the target uses the best next action, whatever action the agent actually takes next, so the agent can explore freely and still learn Q*. In a finite MDP, with every state-action pair visited infinitely often and suitably decreasing learning rates, Q converges to Q* with probability 1. **SARSA** is the on-policy relative: it uses the action actually taken next, Q(s′, a′), learning the value of the exploring policy itself.

For large state spaces Q is a neural network. The **deep Q-network (DQN)** of Mnih and colleagues ("Playing Atari with Deep Reinforcement Learning", 2013; the Nature paper "Human-level control through deep reinforcement learning", 2015) learnt dozens of Atari games from screen pixels using two stabilising tricks: an **experience replay** buffer, sampled at random to break correlations between consecutive steps, and a **target network**, a slowly updated copy used to compute the targets. Because a max over noisy estimates overestimates values, **double Q-learning** (van Hasselt, 2010) chooses the action with one estimate and evaluates it with another.

## Policy gradients and actor-critic methods

Instead of learning values and acting greedily, **policy-gradient** methods adjust a parameterised policy π_θ directly to increase the expected return J(θ). The **policy gradient theorem** (Sutton and colleagues, 2000) gives

`∇J(θ) = E[ ∇ log π_θ(a|s) · Q^π(s,a) ]`

Intuition: make actions that turned out well more likely, in proportion to how well. **REINFORCE** (Williams, 1992) estimates Q^π by the sampled return Gₜ. The estimate is unbiased but noisy, so a **baseline** b(s), usually a learnt estimate of V(s), is subtracted; using the **advantage** A = Q − V keeps the gradient unbiased while cutting variance. **Actor-critic** methods learn both a policy (the actor) and a value function (the critic) that supplies the baseline or a TD estimate of the advantage.

Policy gradients handle continuous actions (joint torques for a robot) and stochastic policies naturally, and they are what fine-tunes language models, whose "actions" are tokens. Their weakness is instability: one large step can wreck a good policy. **Proximal policy optimisation (PPO)** (Schulman and colleagues, "Proximal Policy Optimization Algorithms", 2017) limits each update. With probability ratio ρ = π_θ(a|s) / π_old(a|s), it maximises

`E[ min(ρ·A, clip(ρ, 1 − ε, 1 + ε)·A) ]`, with ε often 0.2,

which removes any incentive to move the ratio outside [1 − ε, 1 + ε] in the direction that would increase the objective. PPO is simple, robust and widely used.

## Exploration

An agent that always exploits its current estimates may never discover a better action. Common strategies:

- **ε-greedy**: act greedily, but with probability ε take a random action. Simple and widely used, though it explores blindly.
- **Softmax (Boltzmann)**: choose actions with probability proportional to exp(Q / τ), so better-looking actions are tried more often.
- **Optimism under uncertainty**: prefer actions whose value is uncertain. In multi-armed bandits, **UCB1** (Auer, Cesa-Bianchi and Fischer, 2002) picks the arm maximising its average reward plus √(2 ln t / nₐ), where nₐ counts its pulls; this keeps the **regret**, the reward lost compared with always playing the best arm, growing only logarithmically in time.
- **Thompson sampling** (Thompson, 1933): sample a plausible model from the posterior and act optimally for it.

## Reinforcement learning from human feedback

For many tasks, such as "write a helpful, honest answer", no reward function can be written down. **RL from human feedback (RLHF)** learns one from comparisons. Christiano and colleagues ("Deep reinforcement learning from human preferences", 2017) trained agents from human judgements of pairs of short video clips; Ouyang and colleagues (2022, InstructGPT) applied the recipe to language models:

1. Collect prompts, sample two or more answers from the model, and ask people which they prefer.
2. Train a **reward model** r_φ with the **Bradley–Terry** loss, −log σ(r_φ(preferred) − r_φ(rejected)), so preferred answers score higher.
3. Optimise the language model with PPO to maximise r_φ minus a penalty β·KL(π_θ ‖ π_ref) that keeps it close to the supervised starting model.

The KL penalty matters because of **reward hacking**: the policy finds outputs that the imperfect reward model scores highly but people would not, such as excessive length or flattery, an instance of Goodhart's law. **Direct preference optimisation (DPO)** (Rafailov and colleagues, "Direct Preference Optimization: Your Language Model is Secretly a Reward Model", 2023) showed that the KL-regularised objective has a closed-form optimum, which allows training directly on preference pairs with a classification-style loss and no separate reward model or PPO loop:

`−log σ( β [ (log π_θ(y_w) − log π_ref(y_w)) − (log π_θ(y_l) − log π_ref(y_l)) ] )`

for a preferred answer y_w and a rejected answer y_l. A newer trend is **RL with verifiable rewards**: for maths or code, an automatic checker gives the reward, avoiding a learnt reward model. DeepSeekMath (Shao and colleagues, 2024) introduced **GRPO**, a PPO variant that replaces the learnt critic with the average reward of a group of answers sampled for the same prompt.

## Open problems and research practice

- **Sample efficiency**: model-free agents often need millions of interactions, acceptable in simulation but not for a physical robot or a medical decision. Model-based RL, which learns P and plans with it, is one response.
- **Generalisation**: agents overfit to training environments; transfer from simulation to the real world is hard.
- **Offline RL**: learning a policy from a fixed dataset, without new interaction, suffers from overestimating actions the data never tried.
- **Reward specification and safety**: getting the reward to mean what we intend, exploring without causing harm, and preventing reward hacking in powerful systems.
- **RL for language-model reasoning**: it is debated how much RL teaches new abilities and how much it sharpens ones learnt in pretraining.

Research methods matter unusually much because RL results are noisy. Henderson and colleagues ("Deep Reinforcement Learning that Matters", 2017) showed that random seeds and implementation details could change conclusions; Agarwal and colleagues (2021) argued for reporting confidence intervals and robust aggregate statistics rather than best runs. A doctoral project typically uses standard environments (the Gymnasium suite, the Arcade Learning Environment for Atari, MuJoCo control tasks, or maths and code tasks for language models), runs many seeds against well-tuned baselines, and uses ablations to find *why* a method helps. Good questions come from failures everyone works around, such as instability or reward hacking.

## Worked examples

**Example 1: Bellman equations by hand.** A corridor has cells 0 to 4. The agent starts at 0, can move left or right (walls at the ends keep it in place), and reaching cell 4 gives reward 1 and ends the episode; all other rewards are 0. γ = 0.9.
- V*(3): moving right reaches the goal: 1 + 0.9 × 0 = 1 (the episode ends, so no future value).
- V*(2) = 0 + 0.9 × V*(3) = 0.9. Likewise V*(1) = 0.81 and V*(0) = 0.729.
- Q*(0, left) = 0 + 0.9 × V*(0) = 0.6561, less than Q*(0, right) = 0.729, so the optimal policy is "always right".
- For the **random** policy (each direction with probability 0.5), the expectation equations form a linear system, for example V(3) = 0.5 × (0 + 0.9 V(2)) + 0.5 × 1. Solving gives V ≈ 0.275, 0.336, 0.472 and 0.712 for cells 0 to 3: much lower, because wandering delays the reward.

**Example 2: Q-learning in Python.** The same corridor, learnt from experience without knowing the rules, and checked against value iteration:

```python
import random

# A corridor of 5 cells: 0 1 2 3 4. Start in 0; reaching 4 gives reward 1 and ends.
N, GOAL, GAMMA = 5, 4, 0.9
ACTIONS = [-1, +1]                      # left, right

def step(s, a):
    s2 = min(max(s + a, 0), N - 1)      # walls at both ends
    return s2, (1.0 if s2 == GOAL else 0.0), s2 == GOAL

# 1. Value iteration (needs the model)
V = [0.0] * N
for sweep in range(100):
    for s in range(GOAL):
        V[s] = max(r + GAMMA * (0 if done else V[s2])
                   for s2, r, done in (step(s, a) for a in ACTIONS))
print("value iteration V*:", [round(v, 4) for v in V])

# 2. Q-learning (needs only experience)
random.seed(0)
Q = [[0.0, 0.0] for _ in range(N)]
alpha, epsilon = 0.1, 0.2
for episode in range(500):
    s, done = 0, False
    while not done:
        if random.random() < epsilon:
            a = random.randrange(2)                    # explore
        else:                                          # exploit (random tie-break)
            a = max((0, 1), key=lambda i: (Q[s][i], random.random()))
        s2, r, done = step(s, ACTIONS[a])
        target = r if done else r + GAMMA * max(Q[s2])
        Q[s][a] += alpha * (target - Q[s][a])          # the Q-learning update
        s = s2
print("Q-learning max_a Q:", [round(max(q), 4) for q in Q])
print("greedy policy:", ["right" if q[1] > q[0] else "left" for q in Q[:GOAL]])
```

Output: value iteration gives [0.729, 0.81, 0.9, 1.0, 0.0]; Q-learning's values after 500 episodes match to four decimal places, and the greedy policy is "right" in every cell. Notice the random tie-break: with all Q values starting at 0, always picking the first action (left) pushes the agent into the wall; with the same seed, the first episode then took 9,921 steps instead of 16.

**Example 3: one REINFORCE step.** A two-armed bandit uses a softmax policy with preferences θ = (0, 0), so each arm has probability 0.5. The agent pulls arm 1 and receives reward 1. For a softmax, ∇ log π(arm 1) = (1 − π₁, −π₂) = (0.5, −0.5). With learning rate 0.1, θ becomes (0.05, −0.05), and the new probability of arm 1 is e^0.05 / (e^0.05 + e^−0.05) ≈ 0.525. With a baseline, a below-average reward would lower it instead.

**Example 4: the PPO clip and preference losses.**
- PPO with ε = 0.2: if the ratio is ρ = 1.5 and the advantage A = 2, the unclipped term is 3 but the clipped one is 1.2 × 2 = 2.4, and the minimum, 2.4, stops further gain from raising ρ. If A = −2, the terms are −3 and −2.4; the minimum is −3, so the update is still pushed to lower this action's probability.
- Reward model: if r(preferred) = 1.2 and r(rejected) = 0.4, the Bradley–Terry loss is −log σ(0.8) ≈ −log 0.690 ≈ 0.371.
- DPO with β = 0.1: suppose log π_θ − log π_ref is +2.0 for y_w and −0.5 for y_l. The margin is 2.5, so the loss is −log σ(0.25) ≈ −log 0.562 ≈ 0.576, below the starting value log 2 ≈ 0.693 when the policy equals the reference.

## Common mistakes

- Confusing reward (immediate) with value (expected long-run return).
- Forgetting that a terminal state has no future value in the target.
- Setting ε = 0 and breaking ties the same way every time, so the agent never explores.
- Reporting one lucky random seed; RL results need many seeds and confidence intervals.
- Trusting a high learnt-reward score without checking real outputs for reward hacking.

## Key terms

- **Return**: the discounted sum of future rewards.
- **Markov decision process**: states, actions, transition probabilities, rewards and a discount factor.
- **Policy**: a rule, possibly random, for choosing actions in each state.
- **Value function**: the expected return from a state (V) or a state-action pair (Q).
- **Bellman equation**: the recursion linking a state's value to immediate reward and the values of next states.
- **Temporal-difference error**: r + γV(s′) − V(s), the gap between prediction and one-step target.
- **Advantage**: Q(s, a) − V(s), how much better an action is than average.
- **Reward hacking**: exploiting flaws in a reward signal to score highly without doing the intended task.

## Check yourself

1. With γ = 0.5, what is the return for rewards 2, 0, 4 received over the next three steps?
Answer: 2 + 0.5 × 0 + 0.25 × 4 = 3.

2. Why does value iteration converge for γ < 1?
Answer: The Bellman optimality update is a contraction by factor γ, so each sweep shrinks the error by at least that factor.

3. What is the difference between the targets of Q-learning and SARSA?
Answer: Q-learning uses the maximum Q value at the next state (off-policy); SARSA uses the Q value of the action the agent actually takes next (on-policy).

4. In the corridor with γ = 0.9, what is V*(1), and why?
Answer: 0.81: three steps to the goal, the reward 1 arrives on the third step and is discounted twice, 0.9².

5. Why is a baseline subtracted in policy-gradient methods?
Answer: It reduces the variance of the gradient estimate without biasing it.

6. What problem does the KL penalty in RLHF address?
Answer: It keeps the policy close to the reference model so it cannot drift into outputs that exploit flaws in the reward model (reward hacking) or lose fluency.

## Sources and further reading

- [Dive into Deep Learning](https://d2l.ai): the reinforcement learning chapter on Markov decision processes, value iteration and Q-learning, with code.
- [arXiv preprints](https://arxiv.org): "Playing Atari with Deep Reinforcement Learning" (Mnih and others, 2013); "Proximal Policy Optimization Algorithms" (Schulman and others, 2017); "Deep reinforcement learning from human preferences" (Christiano and others, 2017); "Deep Reinforcement Learning that Matters" (Henderson and others, 2017); "Direct Preference Optimization: Your Language Model is Secretly a Reward Model" (Rafailov and others, 2023); "DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models" (Shao and others, 2024).
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Markov decision process", "Bellman equation", "Q-learning" and "Multi-armed bandit".
- [Python documentation](https://docs.python.org/3/): the `random` module used in the Q-learning example.
