# Speak instead of typing

The desktop chat has a **Speak** button. It records up to 60 seconds, turns the sound into text on your own computer with [whisper.cpp](https://github.com/ggml-org/whisper.cpp) and puts the words in the message box. Check them, fix anything Whisper misheard, then press **Send**. Nothing is sent to the chat model until you press Send.

The recording stays on this computer. The page sends it to `node server.cjs`, which passes it to whisper.cpp's own server on `127.0.0.1` and saves nothing. Whisper understands about 99 languages, including Hebrew, Russian and English, and picks the language by itself.

## Set it up once

1. Build or download whisper.cpp for your computer. Its README explains both: https://github.com/ggml-org/whisper.cpp
2. Download a model inside the whisper.cpp folder, for example `sh ./models/download-ggml-model.sh base` (about 142 MB). `small` (about 466 MB) is better for Hebrew and Russian. Avoid the `.en` models if you want other languages.
3. Start the speech server and leave it running next to AIdealAI:

```sh
whisper-server --port 8178 -l auto -m models/ggml-base.bin
```

4. Start AIdealAI as usual with `node server.cjs`, open http://127.0.0.1:8787 and press **Speak**. Your browser asks once for the microphone.

Port 8178 keeps the speech server apart from a chat model server on 8080. To use another port, set `AIDEAL_WHISPER`, for example `AIDEAL_WHISPER=http://127.0.0.1:9000/inference node server.cjs`.

`AIDEAL_WHISPER` must point at this computer (`127.0.0.1`, another `127.x.x.x` address, `localhost` or `[::1]`), so the promise above holds. Any other address is refused. AIdealAI also refuses redirects from the speech server, so a local server can't pass your recording on. If you really want a speech server on another machine, set `AIDEAL_WHISPER_REMOTE=1` as well. AIdealAI then warns in the terminal. In the page, pressing **Speak** first asks AIdealAI where recordings go, so the speech server's address is shown before the microphone opens, while you record, while it is sent and in any error message.

## Limits

- Whisper can mishear names, numbers and mixed languages, so always read the text before sending it.
- On silence it sometimes writes markers such as `[BLANK_AUDIO]`. AIdealAI removes text in square or round brackets, so a silent recording never becomes a message. Spoken words that Whisper puts in brackets are removed too.
- Recordings longer than two minutes are refused. The button stops by itself after 60 seconds.
- Only one recording runs at a time. Changing the world or clearing the chat stops the recording, cancels an upload that has started, tells whisper-server to stop working on it and throws away words that haven't arrived yet, so nothing from the old conversation lands in the new one.
- Dictated words are added after what you already typed and never push the message past 2,000 characters. Your own text is never cut. If the words don't all fit, AIdealAI keeps what fits, ending on a whole word, and says how many characters were left out.
- The Android app doesn't have voice input yet.

## Licences

whisper.cpp and OpenAI's Whisper models are MIT licensed, so AIdealAI can still be sold. AIdealAI doesn't include either one: you install them yourself. The recording and WAV code in `index.html` and `speech/whisper.cjs` is our own.

## Tests

`node --test speech/speech.test.cjs` checks the WAV format, the `/transcribe` route, the local-only rule, and the Speak button (double presses, failed starts, clearing mid-recording or mid-transcription, long Hebrew and Russian dictation) against a stand-in for whisper-server. It needs no microphone, model or download. `node --test chat.test.cjs` runs these checks too.
