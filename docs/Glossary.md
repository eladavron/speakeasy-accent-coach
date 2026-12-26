# Glossary

Technical terms used in the project's documentation, mostly from linguistics and speech
technology. See also the [implementation plan](./01-Plan.md).

## Table of contents

- [Linguistics & phonetics](#linguistics--phonetics)
- [Speech technology](#speech-technology)

## Linguistics & phonetics

| Term | Meaning |
|---|---|
| Accent drift | A gradual shift of a speaker's pronunciation away from the target accent, usually back toward native-language habits, e.g. when tired or under cognitive load. The app measures it with unassisted first attempts. |
| Affricate | A consonant that starts as a full stop and releases as a hissing sound, e.g. /tʃ/ in *church* and /dʒ/ in *judge*. |
| Allophone | One of several ways the same phoneme is actually pronounced, depending on context, without changing a word's meaning. E.g. the /t/ in *top* (with a puff of air) and in *water* (a quick tap) are allophones of /t/. |
| ARPABET | A phonetic alphabet for American English written in plain ASCII letters, used by CMUdict. E.g. *sheep* = `SH IY1 P`; the digit marks stress. |
| Articulatory features | How a sound is physically produced: **place** (where in the mouth the airflow is shaped, e.g. lips, teeth, ridge behind the teeth), **manner** (how, e.g. fully stopped, hissing, nasal), and **voicing** (whether the vocal cords vibrate). For vowels: tongue height, tongue backness, and lip rounding. Pronunciation hints are built from the difference in these features between the expected and the produced sound. |
| Aspiration | A small puff of air after a consonant, e.g. the /p/ in *pin* (aspirated) vs *spin* (not). Measured as **voice-onset time (VOT)**, the delay between the consonant's release and the start of voicing. |
| Connected speech | How words change when spoken together in natural speech: **linking** (joining words, *an apple* → "a-napple"), **elision** (dropping sounds, *next day* → "nex' day"), **assimilation** (a sound becoming like its neighbor, *ten boys* → "tem boys"), and **reduction** (unstressed vowels weakening to a schwa /ə/, *to* → "tə"). |
| Contrast | Two sounds that a language treats as different, which learners often confuse, e.g. /i/ vs /ɪ/ (*sheep* vs *ship*). |
| Diphthong | A vowel that glides between two vowel qualities within one syllable, e.g. /aɪ/ in *my*, /oʊ/ in *go*. |
| F0 (fundamental frequency) | The measurable basis of voice pitch. Its contour over time is used to analyze intonation and stress. |
| Flapping | A General American allophone: /t/ or /d/ between vowels becomes a quick tongue tap [ɾ], so *water* sounds like "wader" and *latter* like *ladder*. |
| Fluency | How smoothly speech flows: speaking rate, pauses, and hesitations. |
| Functional load | How much work a contrast does in a language, i.e. how many word pairs it distinguishes. High-functional-load contrasts (e.g. /i/ vs /ɪ/) matter most for being understood. |
| General American (GA) | The broad, regionally neutral accent of US English; the app's first target accent. |
| Homograph | Words spelled the same but pronounced differently, e.g. *read* (present) vs *read* (past). |
| Intonation | The pitch melody of a phrase or sentence, e.g. rising at the end of a yes/no question. |
| IPA | The International Phonetic Alphabet: one symbol per sound, usable for any language. Written between slashes for phonemes (/ʃɪp/) or square brackets for actual pronunciation ([ʃɪp]). |
| L1 / L1 transfer | A speaker's first (native) language. *Transfer* is carrying its sound habits into another language, e.g. saying /s/ for English /θ/ (*think* → "sink"). |
| Lexicon | A pronunciation dictionary: a list of words with their pronunciations, e.g. CMUdict. |
| Minimal pair | Two words that differ in exactly one sound, e.g. *ship*/*sheep*, *fan*/*van*. A **minimal-pair set** groups pairs that drill the same contrast. |
| Phone | A single speech sound as actually produced (from Greek *phōnē*, "sound"), not a telephone. The app scores pronunciation **per phone**: each sound the user was expected to say gets its own score. |
| Phone inventory | The set of distinct sounds an accent uses; about 40 for General American. |
| Phoneme | The smallest unit of sound that distinguishes meaning in a language, e.g. /p/ and /b/ in *pin* vs *bin*. A phone is a concrete realization of a phoneme. |
| Phonological rules | Systematic patterns for how sounds change in context, such as flapping. The app will use them to accept natural pronunciation variants. |
| Prosody | The "music" of speech above individual sounds: rhythm, stress, and intonation. |
| Shadowing | A practice technique: listening to a recording and repeating it immediately or simultaneously, imitating its sounds and rhythm. |
| Stress | The relative emphasis on a syllable, e.g. *RE-cord* (noun) vs *re-CORD* (verb). Dictionaries mark primary and secondary stress. |
| Substitution / deletion / insertion | The three kinds of pronunciation error: saying a different sound than expected, leaving a sound out, or adding an extra one. |
| Variant | An alternative accepted pronunciation of a word, e.g. *either* as /ˈiðɚ/ or /ˈaɪðɚ/. |

## Speech technology

| Term | Meaning |
|---|---|
| Acoustic model | A neural network that listens to audio and outputs, for every short slice of time, how likely each speech sound is. |
| Calibration | Converting raw GOP numbers into meaningful 0–100 scores by fitting them (in this project, with logistic regression) to scores given by human raters. |
| Closest competitor | For each expected phone, the alternative sound (or deletion) that best explains what the user actually said, computed by GOP. It drives the "closest sound" feedback and pronunciation hints. |
| CMUdict | The Carnegie Mellon University Pronouncing Dictionary: about 135,000 English words with their pronunciations in ARPABET. |
| CTC (Connectionist Temporal Classification) | A method that lets a model output a sequence of sounds without being told exactly when each occurs. It uses a special **blank** token for moments between sounds. **CR-CTC** is an improved training variant. |
| Emissions / log-posteriors | An acoustic model's raw output: for each frame, the (log) probability of every token. |
| Endpointing | Detecting that the speaker has finished (sustained silence) so recording can stop automatically. |
| eSpeak | An open-source speech synthesizer whose phonetic symbol set is used by some phone-recognition models. |
| Filterbank features (fbank, log-mel) | A compact description of each audio frame's frequency content on a scale that mimics human hearing. This is what ZIPA takes as input. *Kaldi-compatible* means computed exactly as the Kaldi toolkit does. |
| Forced alignment | Given audio and the sounds that should be in it, finding where each sound starts and ends. |
| Formants (F1, F2) | Resonant frequencies of the vocal tract that distinguish vowels. F1 roughly tracks how open the mouth is and F2 how far forward the tongue is. Usually estimated with **LPC** (linear predictive coding). |
| Frame / frame step | The short audio slices a model processes (tens of milliseconds each). The frame step is the time between consecutive frames (20 ms for ZIPA). |
| G2P (grapheme-to-phoneme) | Converting a word's spelling into its pronunciation, by dictionary lookup (CMUdict) or a model for unknown words (g2p_en, Phonetisaurus, Epitran). |
| GOP (Goodness of Pronunciation) | A per-phone score of how well the audio matches the expected sound compared with alternatives. **LPP** (log posterior probability) is the GOP variant this project uses. **GOPT** is a transformer model that predicts richer scores from GOP features. |
| INT8 quantization | Storing a model's weights as 8-bit integers instead of 32-bit floats: about 4× smaller and faster, with little accuracy loss. |
| Kaldi | A long-established open-source speech recognition toolkit whose feature computation is a de facto standard. |
| ONNX / ONNX Runtime (ORT) | ONNX is an open file format for machine-learning models. ONNX Runtime is the engine that runs such models on a device. |
| OOV (out-of-vocabulary) | A word not in the pronunciation dictionary, which needs a model to guess its pronunciation. |
| PanPhon | An open-source (MIT) table of articulatory features for IPA symbols, a candidate source for the app's feature table. |
| PCC (Pearson correlation coefficient) | How closely two sets of scores agree, from −1 to 1. Used to compare the app's scores with human ratings. |
| PCM, 16 kHz mono | Uncompressed digital audio at 16,000 samples per second on a single channel, the standard input format for speech models. |
| Pitch tracking | Estimating F0 over time from audio. **YIN** is a classic, lightweight pitch-tracking algorithm. |
| sherpa-onnx | An open-source toolkit that packages speech models (VAD, TTS, recognition) for on-device use, with Flutter bindings. |
| speechocean762 | An open dataset of 5,000 English utterances by non-native speakers, each scored by human experts per sentence, word, and phone. Used to calibrate and evaluate scoring. |
| Token | One output unit of an acoustic model. For ZIPA a token is an IPA symbol; one phone may map to one or two tokens. |
| TTS (text-to-speech) | Speech synthesis; in this project, generating the reference pronunciation locally. **Kokoro** and **Piper** are open-source TTS models. |
| VAD (voice activity detection) | Detecting which parts of the audio contain speech versus silence. **Silero VAD** is a small open-source VAD model. |
| Viterbi / trellis | Viterbi is a dynamic-programming algorithm that finds the single most likely alignment of sounds to time. The trellis is the grid of frames × expected tokens it searches. |
| wav2vec 2.0 / XLS-R / MMS | Families of self-supervised speech models (pretrained on unlabeled audio), candidates for future acoustic models. |
| ZIPA | An open-source family of phone-recognition models (Zipformer architecture, CR-CTC training) that output IPA tokens; the planned acoustic model. |
