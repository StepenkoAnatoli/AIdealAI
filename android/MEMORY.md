# Memory in 0.008

Open **Chat history → Saved memories**. Enter a short fact such as “My project is Orion”. Tap **Review memory** and **Save**. With a model installed you can also type “Remember my project is Orion” in chat. Review the proposed key and value first. A repeated key updates the previous value after confirmation. Try “What is my project?” in a new chat.

## What stays where

| Scope | Retention | Recall |
|---|---|---|
| Selected conversation | Up to 48 exchanges, session only by default | Up to six recent completed turns as context allows. Earlier user statements are searchable within this chat. |
| History | Up to 16 conversations, opt in under Chat history | Reopen one to restore its context. Switch on Recall across saved chats separately for direct questions. |
| Saved memories | Up to 128 short facts, independent of chat saving | Explicitly approved on this phone, available across model changes and new conversations. |

**Forget** removes a saved fact from the notebook. **Forget all memories** clears the notebook. Old messages may repeat it. Remove those conversations separately. Turning off chat saving removes stored history and leaves saved facts alone. Session data stays available until the app closes. Simulation runs themselves stay in memory.

## How recall works

For a supported direct question such as “What's my name?”, the app looks for a matching statement in the selected conversation, then an approved fact. The reply identifies its source. If you enable both chat saving and cross-chat recall, a missing answer can come from completed user statements in older chats. Simulation threads are excluded. Different values in different threads trigger a clarification. Delete a chat to remove it from this search. Turning off chat saving resets the recall switch. English and Hebrew name, city and project questions share keys. For other questions, word overlap selects up to two related facts and at most one older user message. The model may misunderstand them or ignore them. Misspellings, ambiguous corrections, multiple facts per sentence and arbitrary language are unreliable. Use a short label and value. The app does not infer facts from model replies.

Nothing in this feature trains the adapter on your conversations. Local Android app storage has no extra encryption layer. Anyone with access to the unlocked app can read saved text. Avoid passwords, sensitive information and secrets. Use deletion controls for both the notebook and any relevant chats.

In 0.008 a direct question that conflicts with an approved note shows both versions and asks which is current. This leaves the note unchanged until you review and save an edit. Supported personal questions with no match acknowledge the gap. A move can be expressed as “I moved to Haifa” or “עברתי לגור בחיפה”. Retrieval of older user messages favours topical statements. See the [external tests and limits](evidence/README.md).
