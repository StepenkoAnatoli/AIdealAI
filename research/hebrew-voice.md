# A Hebrew voice: what we could actually ship

Read on 21 December 2026 from each project's own model card, repository or paper. This updates
[`models-inference-training.md`](models-inference-training.md) §7 item 8, which says there is no
clean tiny Hebrew voice for Android. There are now three worth testing.

**Nothing was listened to or run.** Speed and accuracy below are the makers' own claims.

## Three separate questions

A voice has three sets of rights, and one good licence does not cover the others:

1. **Code**: the program that runs the voice.
2. **Weights**: the trained voice file.
3. **Training data**: the recordings it learned from. If they were non-commercial, a permissive
   tag on the weights may be worth little. If nobody says what they were, we cannot check.

## Shortlist

| | piper-he-noa | ZONOS3-Mini | BlueV3 |
| --- | --- | --- | --- |
| Size | 77 MB, plus about 20 MB for pronunciation | about 1.1 GB in two files | about 200 MB int8, plus 312 MB for pronunciation |
| Code | engine is **GPL-3.0**, so use another runtime | not checked | MIT |
| Weights | CC BY 4.0, credit required | Apache-2.0 | tagged MIT, but the audio decoder is **OpenRAIL-M**, with use restrictions |
| Training data | **named**: 24 hours of synthetic Hebrew made with Chatterbox (MIT) from Knesset sentences, plus LJSpeech (public domain) | 6.1 million hours, "public and private", no terms given | Hebrew recordings **not named**; voices from LibriTTS-R (CC BY 4.0) |
| Maker's claim | none recorded | Hebrew word errors 13 to 15%, but real recordings scored 29% in the same table, so the measure says little; real time on a Pixel 9 | 1.8% Hebrew sound errors; 5 to 22 times real time on a CPU |
| Main doubt | how natural it sounds | the data; no preset Hebrew voice | the decoder's terms and the unnamed data |

Sources: [piper-he-noa](https://huggingface.co/thewh1teagle/piper-he-noa),
[ZONOS3-Mini](https://huggingface.co/Zyphra/ZONOS3-Mini) and its
[paper](https://arxiv.org/abs/2611.16525),
[BlueTTS](https://github.com/maxmelichov/BlueTTS) and
[BlueV3 weights](https://huggingface.co/notmax123/BlueV3-onnx).

## Recommendation

1. **Keep the phone's own Hebrew voice as the default.** Check [network requirements](https://developer.android.com/reference/android/speech/tts/Voice), installed Hebrew data and engine terms. Fall back to text offline.
2. **Test piper-he-noa first.** It is the only one here that is phone-sized, commercially licensed
   and says where its training speech came from. Run it through a runtime that is not GPL, such as
   sherpa-onnx (Apache-2.0), and test preprocessing and native dependencies. GPL permits sales but can require source distribution. Credit [renikud](https://huggingface.co/renikud/renikud) separately if used.
3. **Compare ZONOS3-Mini on the desktop** if quality matters more than size. Record the unknown
   training data as an open risk.
4. **Hold BlueV3** until its decoder terms are accepted on purpose. OpenRAIL-M has use restrictions, not a general ban on sales. Review voice and G2P assets separately. It is not an
   open-source licence and this project classes it as restricted.

The last step of piper-he-noa's data chain is still an inference: Chatterbox's own training
recordings are not named, only its licence. "Cleanest documented chain" is the most we can say.

## Looked at and not shortlisted

| Voice | Why |
| --- | --- |
| LightBlue (`niobures/LightBlue`) | A re-upload. The original and its Hebrew dataset `RanLevi40h` are gone, so its data cannot be checked. BlueV3 replaced it |
| MOSS-TTS-Nano-100M | Tagged `he`, but Hebrew is missing from its own language table, and its README says not to redistribute yet |
| Chatterbox Multilingual V3 | MIT and Hebrew, but large for a phone; about 500,000 hours of unnamed data. Marks its audio with a watermark, which may help with the EU rule in [`release-rules.md`](release-rules.md) |
| VoxCPM2 | Apache-2.0 and Hebrew, but about 8 GB of graphics memory. Desktop only |
| OmniVoice | Code is Apache-2.0, weights are **non-commercial** |
| MamreTTS, `piper-medium-heb`, kokoro-hebrew-nc, ILSpeech data | **Non-commercial**. Named here only, not to be used |

## How to choose

1. Write 60 Hebrew sentences: everyday chat, numbers, dates, names, words with two readings, and
   English inside Hebrew.
2. Ask at least five Hebrew speakers to rate each voice without knowing which is which, for
   correct reading and for naturalness. Count misread words separately.
3. On a mid-range phone, measure the delay before sound, speed after ten minutes, memory and
   download size.
4. Compare with the phone's own voice. If it wins, keep it. ivrit.ai also has a public
   [Hebrew voice comparison](https://huggingface.co/spaces/ivrit-ai/TTS-Arena-Hebrew); its results
   were not read here.
5. Before shipping, save the licence files, the model's commit, and the credit line for CC BY.

A cloned voice of a real person needs that person's written consent, whatever the licence says.
