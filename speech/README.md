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

Port 8178 keeps the speech server apart from a chat model server on 8080. To use another address, set `AIDEAL_WHISPER`, for example `AIDEAL_WHISPER=http://127.0.0.1:9000/inference node server.cjs`.

## Limits

- Whisper can mishear names, numbers and mixed languages, so always read the text before sending it.
- On silence it sometimes writes markers such as `[BLANK_AUDIO]`. AIdealAI removes text in square or round brackets, so a silent recording never becomes a message. Spoken words that Whisper puts in brackets are removed too.
- Recordings longer than two minutes are refused. The button stops by itself after 60 seconds.
- The Android app doesn't have voice input yet.

## Licences

whisper.cpp and OpenAI's Whisper models are MIT licensed, so AIdealAI can still be sold. AIdealAI doesn't include either one: you install them yourself. The recording and WAV code in `index.html` and `speech/whisper.cjs` is our own.

## Tests

`node --test speech/speech.test.cjs` checks the WAV format, the `/transcribe` route and the Speak button against a stand-in for whisper-server. It needs no microphone, model or download. `node --test chat.test.cjs` runs these checks too.
