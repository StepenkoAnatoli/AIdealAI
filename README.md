# AIdealAI

**Can we build a fairer world, and how would we know if we succeeded?**

AIdealAI is a local AI assistant and a simulated civilization. We want to explore how people with unequal starting opportunities can cooperate, prevent suffering and still have a say in decisions that affect them.

Our starting principles are compassion, equal human worth, freedom to disagree and accountability. We want the assistant to question our assumptions, including its creator’s. If a policy helps most people but harms a smaller community, we want that harm visible.

## Talk to AIdealAI

Install [Node.js 22 or newer](https://nodejs.org/) and [Ollama](https://ollama.com/download) on a computer. Start Ollama, download or clone this repository and open a terminal in the project folder. Run these commands once to download the model and start the app.

```sh
ollama pull qwen2.5:1.5b
node server.cjs
```

Open [AIdealAI on this computer](http://127.0.0.1:8787). Scroll to **Ask AIdealAI**, type a question and press **Send**. On later visits, start Ollama and run `node server.cjs` again. Stop the server with Ctrl+C. Opening `index.html` directly runs only the simulation.

Try asking **“Which village benefited most? What would we need to measure before calling the outcome fair?”** Then raise the transport loss and compare again.

The default [Qwen2.5 1.5B](https://ollama.com/library/qwen2.5) model is a roughly 986 MB download. It runs locally with no paid API key. To try another installed local chat model, set the environment variable `AIDEAL_MODEL` to its Ollama name before starting the server.

## What is actually intelligent?

An existing language model generates conversational answers. AIdealAI supplies its guiding principles, the current experiment settings, each village’s results and up to three previous exchanges. Changing the simulated world, refreshing or clearing chat resets context. The app saves no chat database and does not train on your messages.

The model can make mistakes. Check its claims against the table. It cannot change the simulation, make decisions for real people or learn new weights during chat. We have not trained a foundation model.

## First experiment · Two villages, one drought

Two hundred simulated residents live through 60 days. Valley starts with less food and experiences a drought on days 21–40. We replay identical harvest draws under three rules. With default losses of 70% during drought and 10% in transit, these are the means across seeds 1–100.

| Sharing rule | Missed meals per world |
| --- | ---: |
| No sharing | 1,564.04 |
| Within each village | 968.66 |
| Within and then across villages | 152.23 |

One resident missing two meals counts twice. Sharing is automatic, donors keep one spare meal, and hunger has no effect on future work. The numbers depend on these invented rules. They say nothing directly about violence or the best form of government.

## Where we’re going

1. Give residents different needs, trust levels and the choice to cooperate or refuse.
2. Track repeated hunger, unequal starting opportunities and costs to donors alongside total hunger.
3. Let the assistant propose rules in a sandbox. Compare them with simple baselines on unseen worlds and publish failures as well as successes.

## Check the work

```sh
node test.cjs
node --test chat.test.cjs
```

The first checks 100 worlds and daily food accounting. The second exercises the page logic and HTTP server with a simulated Ollama endpoint. Neither measures model quality. To check real inference, run the app with Ollama and compare an answer with the displayed totals.
