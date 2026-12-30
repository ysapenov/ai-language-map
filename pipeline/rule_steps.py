# Steps 1-2 for papers Claude has not read yet: sort them by rule into s1_out (no sign of
# language-model or NLP work), s2_english (LM work, no other language named) and s3 (Claude reads).
# Validation: 300 random papers from each rule step, tagged blind (batches/answers/val12_*).
import duckdb, re
c=duckdb.connect(__import__('pathlib').Path(__file__).resolve().parents[1].joinpath('data/raw/ai_language_map.duckdb').as_posix(),read_only=True)
WEAK=r"(?i)\b(transformers?|transformer-based|pre-?trained|pre-?training|fine-?tun\w*|instruction[- ]tun\w*|prompt\w*|in-context|foundation models?|MLLMs?|VLMs?|LVLMs?|vision-language)\b"
LM=r"(?i)\b(language models?|LLMs?|MLLMs?|VLMs?|LVLMs?|SLMs?|foundation models?|BERT\w*|RoBERTa|ALBERT|ELECTRA|DeBERTa\w*|XLM\w*|mBERT|mT5|T5|BART|GPT[-\w]*|ChatGPT|InstructGPT|LLaMA\w*|Llama\w*|Mistral|Mixtral|Qwen\w*|Gemma|Gemini|Claude|PaLM|Falcon|BLOOM\w*|OPT|Vicuna|Alpaca|DeepSeek\w*|Phi-\d\w*|transformers?|transformer-based|pre-?trained|pre-?training|fine-?tun\w*|instruction[- ]tun\w*|prompt\w*|in-context|chain-of-thought|RLHF|DPO|wav2vec\w*|HuBERT|WavLM|Whisper|XLS-R|w2v-BERT|SeamlessM4T|speech foundation)\b"
LANG=r"(?i)\b(NER|named entity|relation extraction|entity linking|information extraction|text classification|sentiment|hate speech|offensive|stance|fake news|misinformation|speech recognition|speaker|ASR|machine translation|MT|NMT|summari\w*|question answering|QA|parsing|parser|POS|part-of-speech|morpholog\w*|embeddings?|word2vec|wordnet|knowledge graph|retriev\w*|RAG|dialogue|NLI|entailment|paraphras\w*|transliterat\w*|OCR|lexic\w*|natural language|NLP|texts?|textual|linguistic\w*|speech|spoken|sentences?|words?|tokens?|tokeni\w*|vocabular\w*|translation|question answering|summari\w*|dialogues?|conversation\w*|chatbots?|named entit\w*|sentiment|parsing|syntactic|semantic parsing|reading comprehension|ASR|TTS|corpus|corpora|documents?|captions?|instructions?)\b"
RES=r"(?i)\b(dataset|corpus|corpora|benchmark|treebank|lexicon|test set|annotated data)s?\b"
NEW=r"(?i)\b(introduc\w*|present\w*|releas\w*|construct\w*|build\w*|built|creat\w*|collect\w*|curat\w*|compil\w*|propos\w*|new|novel|first)\b"
MULTI=r"(?i)\b(multilingual\w*|cross-?lingual\w*|languages|low-?resource|translation|translat\w+|code-?switch\w*|code-?mix\w*|dialects?|non-English|bilingual|language pairs?|under-?resourced|indigenous|African|Asian|European|Indic|Arabic|Chinese|Japanese|Korean|German|French|Spanish)\b"
rows=c.sql("""select p.paper_id, coalesce(p.title,''), coalesce(p.abstract,''),
  p.paper_id in (select paper_id from paper_language_candidate where language not in ('en','eng')) as nonen
  from dim_paper d join papers p using(paper_id) where p.paper_id not in (select paper_id from claude_tagged)""").fetchall()
import collections, json
cnt=collections.Counter(); assign={}
lm=re.compile(LM); weak=re.compile(WEAK); lang=re.compile(LANG); res=re.compile(RES); new=re.compile(NEW); multi=re.compile(MULTI)
for pid,t,a,nonen in rows:
    txt=t+" . "+a
    if len(a)<100: k="no_abstract"
    elif not nonen and not lm.search(txt) and not (lang.search(txt) and re.search(r"(?i)\b(model|neural|network|learning|system|classifier|method)s?\b", txt)) and not (weak.search(txt) and lang.search(txt)) and not (res.search(txt) and new.search(txt) and lang.search(txt)): k="s1_out"
    elif not nonen and not multi.search(txt) and lm.search(txt): k="s2_english"
    else: k="s3"
    cnt[k]+=1; assign[pid]=k
print(len(rows), cnt)
json.dump(assign, open('data/raw/rule_steps.json','w'))
