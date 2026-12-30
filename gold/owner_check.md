# Gold set: 20 papers for the owner to check

**Result (Dec 30, 2026):** the owner agreed with all 20 labels. His notes: #1 is not about languages and stays out; #17 is in scope (speech, English and Chinese); #19 is in scope (speech, Southern Bantu languages, kept as six separate languages).

These 20 come from the 100-paper gold set (`gold.jsonl`), labelled by Claude from the full text. They include every low-confidence label, 8 medium and 8 high. For each one, check the title and, if needed, the paper; then reply with the numbers that are wrong and what should change (e.g. "5: Kazakh should be studied"). Rules: `docs/methodology.md` and `gold/GUIDELINES.md`.

## 1. [Regex Queries over Incomplete Knowledge Bases](https://arxiv.org/abs/2005.00480)

- **In scope:** no · **confidence:** high · group: out_of_scope
- **Studied languages:** —
- **Mentioned only:** English (eng)
- **Categories:** — · **generative LLM:** no
- **Why:** Regex queries over KB embeddings (RotatE-Box) on FB15K and Wikidata subsets; no natural-language text or language model.

## 2. [Detecting de minimis Code-Switching in Historical German Books](https://aclanthology.org/2020.coling-main.163/)

- **In scope:** yes · **confidence:** low · group: multilingual
- **Studied languages:** German (deu), Latin (lat), French (fra), English (eng), Italian (ita), Spanish (spa), Greek (ell), Nepali (nep), Hindi (hin), Modern Standard Arabic (arb), Egyptian Arabic (arz)
- **Mentioned only:** —
- **Categories:** dataset_benchmark, analysis · **generative LLM:** no
- **Why:** Sec 3: code-switching annotations of German DTA books (Latin, French, English, Italian, Spanish, Greek spans); LinCE corpora compared; only logistic regression and LSTM, no pretrained LM; in scope as annotated corpus.

## 3. [Using Speech and NLP Resources to build an iCALL platform for a minority language, the story of An Scéalaí, the Irish experience to date](https://aclanthology.org/2022.computel-1.14/)

- **In scope:** yes · **confidence:** medium · group: low_resource
- **Studied languages:** Irish (gle)
- **Mentioned only:** —
- **Categories:** dataset_benchmark, survey_other · **generative LLM:** no
- **Why:** Describes An Scéalaí iCALL platform for Irish (TTS, ASR, grammar checker, no pretrained LM) that harvests the An Corpas Cliste learner corpus (42,542 stories, Section 3.4). In scope only via corpus creation.

## 4. [Caveats of Measuring Semantic Change of Cognates and Borrowings using Multilingual Word Embeddings](https://aclanthology.org/2022.lchange-1.10/)

- **In scope:** yes · **confidence:** medium · group: out_of_scope
- **Studied languages:** Spanish (spa), French (fra), Italian (ita), Portuguese (por), Romanian (ron), Latin (lat), Old Spanish (osp), Middle French (frm), English (eng)
- **Mentioned only:** —
- **Categories:** dataset_benchmark, analysis, pretraining_adaptation · **generative LLM:** no
- **Why:** Sec 3-4: new cognate/borrowing lexicon; FastText and mBERT embeddings (mBERT fine-tuned on Old Spanish/Middle French corpora) for ES, FR, IT, PT, RO, LA, OSP, FRM, EN; semantic change analysis.

## 5. [MRL Parsing Without Tears: The Case of Hebrew](https://aclanthology.org/2024.findings-acl.269/)

- **In scope:** yes · **confidence:** high · group: low_resource
- **Studied languages:** Hebrew (heb)
- **Mentioned only:** —
- **Categories:** task_finetuning · **generative LLM:** no
- **Why:** Sec 2.4/4: DictaBERT fine-tuned as expert classifiers for Hebrew segmentation, morphology, dependency parsing, NER on UD Hebrew, NEMO, IAHLT corpora.

## 6. [COMMIT: Code-Mixing English-Centric Large Language Model for Multilingual Instruction Tuning](https://aclanthology.org/2024.findings-naacl.198/)

- **In scope:** yes · **confidence:** high · group: high_resource
- **Studied languages:** Greek (ell), Hindi (hin), Thai (tha), Tamil (tam), Bengali (ben), English (eng)
- **Mentioned only:** —
- **Categories:** pretraining_adaptation, task_finetuning · **generative LLM:** yes
- **Why:** Sec 4/Table 1: LLaMA-7B code-mixed continual LM and instruction tuning from English data; evaluated on MLQA, XQuAD, IndicQA for el, hi, th, ta, bn.

## 7. [LLaMAs Have Feelings Too: Unveiling Sentiment and Emotion Representations in LLaMA Models Through Probing](https://aclanthology.org/2025.acl-long.306/)

- **In scope:** yes · **confidence:** high · group: no_language
- **Studied languages:** English (eng)
- **Mentioned only:** —
- **Categories:** analysis, evaluation · **generative LLM:** yes
- **Why:** Sec. 4: probes hidden layers of Llama 3.x (1B-8B) for sentiment/emotion on English datasets IMDB, SST-2, Rotten Tomatoes, Emotion; compares with prompting.

## 8. [ANVITA : A Multi-pronged Approach for Enhancing Machine Translation of Extremely Low-Resource Indian Languages](https://aclanthology.org/2025.wmt-1.101/)

- **In scope:** yes · **confidence:** high · group: low_resource
- **Studied languages:** Nyishi (njz), Khasi (kha), Kokborok (trp), Bodo (brx), English (eng)
- **Mentioned only:** Assamese (asm), Mizo (lus), Manipuri (mni)
- **Categories:** task_finetuning, pretraining_adaptation · **generative LLM:** yes
- **Why:** WMT25 Indic LR task: NLLB and ByT5 fine-tuned for Nyishi/Khasi/Kokborok<->English, vocabulary extension; Bodo corpus used to augment Kokborok (Sections 5.1-5.5, Table 1).

## 9. [OMAN-SPEECH: A Multi-Layer Annotated Speech Corpus for Omani Arabic Dialects](https://aclanthology.org/2026.abjadnlp-1.31/)

- **In scope:** yes · **confidence:** medium · group: low_resource
- **Studied languages:** Omani Arabic (acx), English (eng)
- **Mentioned only:** —
- **Categories:** dataset_benchmark · **generative LLM:** no
- **Why:** Abstract: ~40h Omani Arabic speech corpus with Arabic transcription, English translation and IPA; no model baselines (Whisper/wav2vec left to future work). Speech corpus, borderline scope.

## 10. [Fine-Grained Absolute Evaluation of Utterance Naturalness in Japanese AIWolf Dialogue: An Agreement Analysis between Human Annotators and LLM Judges](https://aclanthology.org/2026.aiwolfdial-1.11/)

- **In scope:** yes · **confidence:** high · group: high_resource
- **Studied languages:** Japanese (jpn)
- **Mentioned only:** —
- **Categories:** evaluation · **generative LLM:** yes
- **Why:** 150 utterances from Japanese AIWolf five-player track scored by 3 human annotators and 3 LLM judges (DeepSeek, GPT-5.6-luna, Qwen3.6-27B); agreement analysis.

## 11. [Towards the Morphological Annotation of North Markian (Low German)](https://aclanthology.org/2026.lrec-1.916/)

- **In scope:** yes · **confidence:** medium · group: low_resource
- **Studied languages:** Low German (North Markian) (nds)
- **Mentioned only:** German (deu), Dutch (nld)
- **Categories:** dataset_benchmark · **generative LLM:** no
- **Why:** New POS/morphologically annotated corpus of North Markian Low German, bootstrapped with HMM taggers and FST morphology (Sections 3-5); LLM transliteration attempts only noted as failed in Limitations.

## 12. [Evaluating Nepali NER and POS Tagging Models on the Achhami Dialect](https://aclanthology.org/2026.sigul-1.21/)

- **In scope:** yes · **confidence:** medium · group: low_resource
- **Studied languages:** Nepali (nep), Achhami (Nepali dialect) (dty)
- **Mentioned only:** —
- **Categories:** dataset_benchmark, evaluation, task_finetuning · **generative LLM:** yes
- **Why:** Abstract/Sec 3: 300 Standard Nepali-Achhami parallel sentences with NER/POS labels; NepBertA, mBERT, XLM-R fine-tuned; GPT-4o Mini, Claude 3.5 Haiku, Llama 3.1 zero-shot. Achhami coded dty (Doteli group).

## 13. [Sequential Modelling with Applications to Music Recommendation, Fact-Checking, and Speed Reading](https://arxiv.org/abs/2109.06736)

- **In scope:** yes · **confidence:** low · group: out_of_scope
- **Studied languages:** English (eng)
- **Mentioned only:** —
- **Categories:** dataset_benchmark · **generative LLM:** no
- **Why:** PhD thesis; fact-checking part builds MultiFC English claim benchmark (Politifact, Snopes) and check-worthiness data; models BiLSTM/GloVe, no pretrained LM; music recommendation non-language. Borderline.

## 14. ["Why is this misleading?": Detecting News Headline Hallucinations with Explanations](https://arxiv.org/abs/2302.05852)

- **In scope:** yes · **confidence:** medium · group: no_language
- **Studied languages:** English (eng)
- **Mentioned only:** —
- **Categories:** dataset_benchmark, task_finetuning · **generative LLM:** yes
- **Why:** Sec 4-5: T5-11B fine-tuned on eSNLI/ANLI and new 6k headline-article dataset to classify and generate explanations; examples and public benchmarks (FEVER, TRUE) are English; language never stated explicitly.

## 15. [ALKAFI-LLAMA3: Fine-Tuning LLMs for Precise Legal Understanding in Palestine](https://arxiv.org/abs/2412.14771)

- **In scope:** yes · **confidence:** high · group: no_language
- **Studied languages:** Arabic (ara)
- **Mentioned only:** English (eng)
- **Categories:** task_finetuning, dataset_benchmark · **generative LLM:** yes
- **Why:** Llama-3.2-1B-Instruct fine-tuned on synthetic Arabic legal QA pairs generated from Palestinian laws (Table 1 prompt: questions and answers in Arabic); dataset PalestineLaw-SynthQA released (Sections 5-6).

## 16. [MMReview: A Multidisciplinary and Multimodal Benchmark for LLM-Based Peer Review Automation](https://arxiv.org/abs/2508.14146)

- **In scope:** yes · **confidence:** medium · group: no_language
- **Studied languages:** English (eng)
- **Mentioned only:** —
- **Categories:** dataset_benchmark, evaluation · **generative LLM:** yes
- **Why:** MMReview benchmark of 240 papers with reviews from ICLR/NeurIPS (OpenReview) and Nature Communications; 21 LLMs/MLLMs evaluated. Language never stated; English from sources.

## 17. [InstructAudio: Unified speech and music generation with natural language instruction](https://arxiv.org/abs/2511.18487)

- **In scope:** yes (speech rule) · **confidence:** low · group: high_resource
- **Studied languages:** English (eng), Chinese (zho)
- **Mentioned only:** —
- **Categories:** task_finetuning · **generative LLM:** yes
- **Why:** Speech/music generation (TTS/TTM) diffusion model trained on English and Chinese audio; Qwen2.5-7B used only as frozen instruction encoder; not LM research on a language.

## 18. [Structure-Preserving Document Translation via Multi-Stage LLM Pipeline: A Case Study in Marathi](https://arxiv.org/abs/2606.28796)

- **In scope:** yes · **confidence:** medium · group: high_resource
- **Studied languages:** Marathi (mar), English (eng)
- **Mentioned only:** —
- **Categories:** evaluation, survey_other · **generative LLM:** yes
- **Why:** Pipeline system: OCR + API LLM translation of Marathi government PDFs into English; qualitative evaluation of translation quality and layout preservation (Sec 4).

## 19. [Tone-Conditioned Curriculum Learning for Low-Resource Bantu Speech Recognition](https://arxiv.org/abs/2606.31642)

- **In scope:** yes (speech rule) · **confidence:** low · group: low_resource
- **Studied languages:** Zulu (zul), Xhosa (xho), Southern Sotho (sot), Tswana (tsn), Venda (ven), Tsonga (tso)
- **Mentioned only:** —
- **Categories:** task_finetuning, evaluation · **generative LLM:** no
- **Why:** Speech-only ASR: fine-tunes Whisper, W2V-BERT, MMS speech models on Swivuriso and NCHLT for 6 Southern Bantu languages; no text language model. Borderline if speech foundation models count.

## 20. [Why We Care About Understanding: Competence through Predictive Compression](https://arxiv.org/abs/2609.04962)

- **In scope:** no · **confidence:** high · group: out_of_scope
- **Studied languages:** —
- **Mentioned only:** —
- **Categories:** — · **generative LLM:** no
- **Why:** Philosophy paper on understanding and compression; no model training, evaluation or dataset (abstract, keywords).
