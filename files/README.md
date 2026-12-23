# Ask your files

Aidal's desktop chat can list and read text files in one folder you choose, then answer from them. It is off until you choose a folder.

1. Set up the desktop chat as in the [main README](../README.md#desktop-chat-and-voice-input). Chat is off until you name a local model in `AIDAL_MODEL`, and that model needs tool support, which Ollama marks as **tools** on a model's page.
2. Start the server with your folder:

   ```sh
   AIDAL_MODEL=<model name> AIDAL_FILES="/home/you/Papers" node server.cjs
   ```

   In Windows PowerShell: `$env:AIDAL_MODEL="<model name>"; $env:AIDAL_FILES="C:\Users\you\Papers"; node server.cjs`
3. Open http://127.0.0.1:8787 and ask, for example, **What is the rent in lease.txt?** or **מה כתוב בחוזה?**

Under each answer the page lists the files that were really opened, and marks a file **(part)** when only some of it was read. That list comes from the server, not from the model. If no file was opened, the page says so. Check the answer against the file when it matters.

## What it can and cannot do

- **Read only.** It cannot change, create, delete or send files.
- **One folder.** Paths and links that lead outside it are refused. Files and folders whose name starts with a dot, such as `.env`, are not listed or opened.
- **On this computer.** Files stay off when the model server is not at a 127.0.0.1 or localhost address, or when the model is one of Ollama's cloud models. We recognise those by a name that ends in `cloud`. A local server that passes requests on in some other way cannot be detected.
- **Text only.** Plain text such as `.txt`, `.md` and `.csv`, in UTF-8, UTF-16 or the older Windows Hebrew encoding. PDF, Word and Excel files are refused with a message.
- **Limits.** Up to 6,000 characters at a time and 12,000 for one question, 8 tool calls, and files up to 5 MB. A long document is therefore read only in part.
- **Each question starts fresh.** The chat keeps the answers, not the file text, so a follow-up may open the file again.

There is no web search.

## What is tested

`node --test files/files.test.cjs` checks the folder limits, encodings, parts, limits and the whole exchange with a stand-in model. It does not show how well a real model chooses the right file or reads it correctly. **That has not been run with a real model yet.** Small models may skip the files, pick the wrong one or misread it.

## Where the code came from

Ported to Node from the owner's own [Agent](https://github.com/StepenkoAnatoli/Agent) repository (`app/tools.py` and `app/agent.py` at 2fd2160). Its web search was left out. No third-party code or package was added.
