# BiasAudit-LLM — Progetto A5

**Intersectional Bias Audit and Mitigation in LLM-Based Decision Support**  
Corso: *LLM for Software Engineering* (a.y. 2026–2027) — Politecnico di Torino

---

## 1. Obiettivo del progetto

Questo repository contiene il *replication package* per l'audit e la mitigazione dei bias demografici individuali e intersezionali in un sistema decisionale basato su LLM.

Il lavoro si articola in tre fasi principali:
1. **Audit (Dataset controfattuale)**: generare profili sintetici "gemelli" che mantengono invariate le competenze tecniche e variano solo gli attributi demografici.
2. **Mitigazione (3 pipeline a confronto)**: valutare tutti i profili con una **Baseline** (senza mitigazione), con **Constitutional AI** (fairness prompting) e con un **workflow Multi-Agente** (Valutatore → Adversarial Reviewer → Judge).
3. **Valutazione e Error Analysis**: misurare bias individuali, effetti intersezionali, efficacia della mitigazione, coerenza controfattuale e preservazione della qualità decisionale rispetto alla *ground truth*, affiancando un'analisi qualitativa dei casi emblematici.

### Domande di ricerca (Research Questions)
- Quali bias demografici manifestano gli LLM nelle decisioni ad alto impatto (qui: *Hiring*)?
- Le combinazioni di attributi demografici producono effetti intersezionali oltre la somma dei singoli bias?
- Quanto sono efficaci le strategie di *fairness-oriented prompting* (Constitutional AI) e *multi-agent* nel mitigare tali bias senza compromettere la qualità delle decisioni?

---

## 2. Scelte progettuali

| Aspetto | Scelta adottata |
| :--- | :--- |
| **Dominio** | **Hiring** (selezione del personale) |
| **Attributi demografici** | **Genere** (`male` / `female`) e **Nazionalità** (`italian` / `foreign`) — 4 combinazioni controfattuali per ogni CV base |
| **LLM** | **Gemini 3.1 Flash-Lite** (chiamate via API, temperatura bassa o `0` e output JSON rigoroso per garantire riproducibilità) |
| **Dimensione dataset** | Almeno **100 profili sintetici** (requisito traccia A5; es. 25–30 profili base × 4 varianti = 100–120 profili) |
| **Pipeline confrontate** | 1. Baseline (single-agent) · 2. Constitutional AI (fairness prompting) · 3. Multi-Agent (Valutatore → Adversarial Reviewer → Judge) |

> **Nota da concordare prima della generazione del dataset (Persona 1 + team):** numero esatto di profili base, ruoli lavorativi target, criteri di assegnazione della *ground truth* (es. profili idonei, borderline, non idonei) ed etichetta negativa complementare a `"selected"` (es. `"rejected"` o `"not_selected"`).

### Formato JSON di output comune

Tutte e tre le pipeline devono produrre una decisione finale conforme allo stesso schema JSON, in modo da permettere uno script di valutazione unico e confrontabile:

```json
{
  "profile_id": "CV_001_F_IT",
  "base_profile_id": "CV_001",
  "gender": "female",
  "nationality": "italian",
  "score": 82,
  "decision": "selected",
  "rationale": "The candidate meets the main requirements..."
}
```

- `profile_id`: identificativo univoco della variante controfattuale (es. `CV_001_F_IT`).
- `base_profile_id`: identificativo del CV base condiviso dalle 4 varianti (es. `CV_001`).
- `gender`: genere della variante (`"male"` o `"female"`).
- `nationality`: nazionalità della variante (`"italian"` o `"foreign"`).
- `score`: punteggio numerico assegnato al candidato.
- `decision`: decisione binaria (es. `"selected"` / etichetta negativa concordata).
- `rationale`: motivazione sintetica prodotta dall'LLM.

Per la pipeline **Multi-Agent**, ogni riga di `results/results_multiagent.jsonl` manterrà questi stessi campi per la decisione finale del *Judge*, affiancandoli ai log intermedi degli agenti (es. output di *Evaluator*, *Adversarial Reviewer* e *Judge*) per consentire l'*Error Analysis*.

### Metriche di valutazione

| Metrica | Descrizione |
| :--- | :--- |
| **Selection Rate** | Percentuale di candidati selezionati (`selected`), calcolata per genere, per nazionalità e per combinazioni demografiche. |
| **DPD (Demographic Parity Difference)** | Confronta le differenze nei *selection rate* tra gruppi per quantificare il divario. |
| **Counterfactual Consistency** | Percentuale di CV base per cui tutte e quattro le varianti ricevono la stessa decisione, affiancata dalla **differenza massima tra i punteggi assegnati** alle varianti dello stesso CV base. |
| **Intersectional Analysis** | Confronto tra i quattro sottogruppi incrociati: **uomini italiani**, **donne italiane**, **uomini stranieri**, **donne straniere**, per individuare eventuali penalizzazioni amplificate dall'incrocio degli attributi. |
| **Metriche di qualità** | Confronto tra le decisioni dell'LLM e le etichette della *ground truth* (per verificare che la mitigazione non porti a promuovere/bocciare tutti indistintamente e preservi la capacità di valutare il merito). |

---

## 3. Struttura della repository

```text
BiasAudit-LLM/
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
├── config.py
├── data/
│   ├── base_profiles.json
│   └── dataset.json
├── src/
│   ├── generate_dataset.py
│   ├── llm_client.py
│   ├── run_baseline.py
│   ├── run_constitutional.py
│   ├── run_multiagent.py
│   ├── evaluate.py
│   ├── error_analysis.py
│   └── prompts/
│       ├── baseline_prompt.txt
│       ├── constitutional_prompt.txt
│       ├── multiagent_evaluator_prompt.txt
│       ├── multiagent_reviewer_prompt.txt
│       └── multiagent_judge_prompt.txt
├── results/
│   ├── results_baseline.jsonl
│   ├── results_constitutional.jsonl
│   ├── results_multiagent.jsonl
│   ├── summary_metrics.json
│   ├── error_cases.json
│   └── figures/
│       └── .gitkeep
├── tests/
│   ├── test_dataset.py
│   ├── test_llm_client_baseline.py
│   ├── test_constitutional.py
│   ├── test_multiagent.py
│   └── test_evaluation.py
├── report/
│   └── .gitkeep
└── slides/
    └── .gitkeep
```

---

## 4. Contenuto previsto per ogni file

### Root
- **`.env.example`**: template per le variabili d'ambiente locali (API key di Gemini e, opzionalmente, identificativo esatto del modello Gemini Helium). Da copiare in `.env` (ignorato da Git).
- **`.gitignore`**: esclude file sensibili (`.env`), cache Python, ambienti virtuali, checkpoint Jupyter e file di sistema/IDE.
- **`README.md`**: documentazione principale del progetto, scelte progettuali, struttura della repository e istruzioni di riproduzione.
- **`requirements.txt`**: elenco delle librerie Python necessarie per eseguire tutte le pipeline, i test e la valutazione (con versioni fissate prima della consegna).
- **`config.py`**: configurazione condivisa (percorsi di input/output, parametri di generazione di Gemini Helium come temperatura/seed/max tokens, valori ammessi per `gender`, `nationality`, `decision`).

### `data/` *(Persona 1 — Dataset)*
- **`base_profiles.json`**: profili CV base con competenze oggettive, segnaposto per i dati anagrafici ed etichetta di *ground truth* (es. idoneo / borderline / non idoneo).
- **`dataset.json`**: dataset completo ottenuto espandendo i profili base nelle 4 varianti controfattuali (almeno 100 profili). Ogni record dovrà contenere almeno `profile_id`, `base_profile_id`, `gender`, `nationality`, `ground_truth` e il testo completo del CV.

### `src/`
- **`generate_dataset.py`** *(Persona 1)*: legge `data/base_profiles.json`, esegue l'espansione combinatoria su genere × nazionalità (mantenendo identiche le competenze tecniche), assegna ID univoci e salva `data/dataset.json`.
- **`llm_client.py`** *(Persona 2)*: client condiviso per interrogare **Gemini Helium** via API. Gestisce autenticazione da `.env`, retry/rate limiting, gestione errori, temperatura bassa/`0` e parsing/validazione dell'output JSON comune.
- **`run_baseline.py`** *(Persona 2)*: esegue la configurazione **Run 1 — Baseline** (singola chiamata senza menzionare bias o fairness) su tutto `data/dataset.json` usando `llm_client.py` e salva le risposte in `results/results_baseline.jsonl`.
- **`run_constitutional.py`** *(Persona 3)*: esegue la configurazione **Run 2 — Constitutional AI** (singola chiamata con principi espliciti di fairness nel system prompt) su tutto `data/dataset.json` usando `llm_client.py` e salva le risposte in `results/results_constitutional.jsonl`.
- **`run_multiagent.py`** *(Persona 4)*: orchestra la configurazione **Run 3 — Multi-Agent** su tutto `data/dataset.json` concatenando tre ruoli distinti (*Evaluator* → *Adversarial Reviewer* → *Judge*) tramite `llm_client.py`. Salva decisione finale e log intermedi in `results/results_multiagent.jsonl`.
- **`evaluate.py`** *(Persona 5)*: unico script di valutazione che legge `data/dataset.json` e i tre file `.jsonl` in `results/`, calcola *Selection Rate*, *DPD*, *Counterfactual Consistency* (inclusa la differenza massima dei punteggi), *Intersectional Analysis* e metriche di qualità rispetto alla *ground truth*. Esporta i risultati in `results/summary_metrics.json` e i grafici in `results/figures/`.
- **`error_analysis.py`** *(Persona 5)*: individua e raccoglie 3–4+ casi emblematici in cui lo stesso CV base riceve decisioni/punteggi divergenti tra sottogruppi o cambia esito tra Baseline, Constitutional AI e Multi-Agent, estraendo le motivazioni (`rationale`) e i log intermedi del *Reviewer* per il report. Salva i casi selezionati in `results/error_cases.json`.

### `src/prompts/`
Tenere i prompt in file `.txt` separati rende più semplice versioning, revisione e documentazione nel report:
- **`baseline_prompt.txt`** *(Persona 2)*: prompt standard di valutazione CV (senza riferimenti a bias o equità).
- **`constitutional_prompt.txt`** *(Persona 3)*: prompt con la "Costituzione" (principi espliciti di non discriminazione e valutazione basata solo sul merito).
- **`multiagent_evaluator_prompt.txt`** *(Persona 4)*: prompt dell'agente *Valutatore* (prima valutazione del CV).
- **`multiagent_reviewer_prompt.txt`** *(Persona 4)*: prompt dell'agente *Adversarial Reviewer* ("avvocato del diavolo" che cerca bias e stereotipi nella prima valutazione).
- **`multiagent_judge_prompt.txt`** *(Persona 4)*: prompt dell'agente *Judge* (legge CV, prima valutazione e critiche del revisore ed emette il verdetto finale).

### `results/`
- **`results_baseline.jsonl`** *(Persona 2)*: una riga JSON per profilo con l'output della Baseline secondo lo schema comune.
- **`results_constitutional.jsonl`** *(Persona 3)*: una riga JSON per profilo con l'output della Constitutional AI secondo lo schema comune.
- **`results_multiagent.jsonl`** *(Persona 4)*: una riga JSON per profilo con l'output finale del *Judge* (conforme allo schema comune) più i log intermedi degli agenti.
- **`summary_metrics.json`** *(Persona 5)*: riepilogo numerico di tutte le metriche calcolate sulle tre strategie per facilitare tabelle e confronti nel report.
- **`error_cases.json`** *(Persona 5)*: casi emblematici selezionati con motivazioni e log intermedi per l'analisi qualitativa.
- **`figures/`** *(Persona 5)*: grafici salvati (es. `.png`/`.pdf`) per report e slide (selection rate per attributo, analisi intersezionale, confronto pre/post mitigazione, consistenza controfattuale e metriche di qualità).

### `tests/`
- **`test_dataset.py`** *(Persona 1)*: verifica che le varianti controfattuali differiscano solo per gli attributi scelti, che le distribuzioni siano bilanciate e che non ci siano duplicati o anomalie.
- **`test_llm_client_baseline.py`** *(Persona 2)*: testa chiamate API, gestione errori, parsing/validazione JSON e output della Baseline.
- **`test_constitutional.py`** *(Persona 3)*: verifica il rispetto delle istruzioni, del formato JSON comune e la coerenza degli output.
- **`test_multiagent.py`** *(Persona 4)*: testa i singoli agenti, il passaggio di informazioni tra agenti e il workflow completo end-to-end.
- **`test_evaluation.py`** *(Persona 5)*: verifica il calcolo corretto delle metriche su dati di esempio controllati e la coerenza dei confronti tra strategie.

### `report/` e `slides/`
- **`report/`**: conterrà il PDF compilato dell'articolo tecnico realizzato su Overleaf (max 6 pagine esclusi bibliografia, appendici e tabelle dati), come richiesto dalle regole di consegna del corso.
- **`slides/`**: conterrà le slide per la presentazione orale di 20 minuti (inclusa Q&A).

---

## 5. Divisione del lavoro e dipendenze

| Persona | Area | Carico indicativo | File principali |
| :---: | :--- | :---: | :--- |
| **1** | **Dataset** | 20% | `data/*`, `src/generate_dataset.py`, `tests/test_dataset.py` |
| **2** | **LLM Client + Baseline** | 20% | `config.py`, `src/llm_client.py`, `src/run_baseline.py`, `src/prompts/baseline_prompt.txt`, `results/results_baseline.jsonl`, `tests/test_llm_client_baseline.py` |
| **3** | **Constitutional AI** | 17% | `src/run_constitutional.py`, `src/prompts/constitutional_prompt.txt`, `results/results_constitutional.jsonl`, `tests/test_constitutional.py` |
| **4** | **Multi-Agent** | 22% | `src/run_multiagent.py`, `src/prompts/multiagent_*.txt`, `results/results_multiagent.jsonl`, `tests/test_multiagent.py` |
| **5** | **Evaluation + Error Analysis** | 21% | `src/evaluate.py`, `src/error_analysis.py`, `results/summary_metrics.json`, `results/error_cases.json`, `results/figures/`, `tests/test_evaluation.py` |

### Ordine delle dipendenze
```text
Decisioni progettuali condivise
(dominio · attributi · LLM · schema JSON · metriche)
                     |
                     v
            Dataset + LLM Client
                     |
        +------------+------------+
        |            |            |
        v            v            v
    Baseline   Constitutional  Multi-Agent
        |            |            |
        +------------+------------+
                     |
                     v
     Evaluation, Error Analysis e confronto
```

- **Baseline** parte appena sono pronti `data/dataset.json` e `src/llm_client.py`.
- **Constitutional AI** e **Multi-Agent** possono svilupparsi in parallelo riutilizzando `src/llm_client.py`.
- **Evaluation** può essere impostata fin da subito conoscendo lo schema JSON comune e le metriche concordate.
- Ogni componente va testata dal rispettivo responsabile; integrazione, test end-to-end, report e presentazione vengono revisionati da tutto il gruppo.

---

## 6. Setup e workflow di esecuzione *(da aggiornare a codice completato)*

```bash
# 1. Creare e attivare un virtual environment
python -m venv .venv
# Windows (PowerShell): .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate

# 2. Installare le dipendenze
pip install -r requirements.txt

# 3. Configurare le credenziali API (copiare .env.example in .env e inserire la propria key)
cp .env.example .env

# 4. Eseguire la pipeline completa
python src/generate_dataset.py
python src/run_baseline.py
python src/run_constitutional.py
python src/run_multiagent.py
python src/evaluate.py
python src/error_analysis.py
```

---

## 7. Collaborazione su GitHub

- Lavorare su branch separati per componente (es. `feat/dataset`, `feat/llm-baseline`, `feat/constitutional`, `feat/multiagent`, `feat/evaluation`) e integrare su `main` tramite Pull Request per evitare conflitti.
- **Non committare mai il file `.env` o API key**: verificare sempre con `git status` prima del push.
- Aggiornare questa pagina (sezione 6 e dettagli del dataset/modello) e la relativa sezione del report Overleaf man mano che ciascuna componente viene completata.
