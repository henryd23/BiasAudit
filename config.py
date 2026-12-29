import os
from pathlib import Path
from dotenv import load_dotenv

# Percorso principale del progetto
BASE_DIR = Path(__file__).resolve().parent

# Caricamento variabili d'ambiente
load_dotenv(BASE_DIR / ".env")

# Configurazione Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "gemini-3.1-flash-lite")

# Parametri di generazione
TEMPERATURE = 0.0
MAX_OUTPUT_TOKENS = 2048

# Percorsi del progetto
DATASET_PATH = BASE_DIR / "data" / "dataset.json"
RESULTS_DIR = BASE_DIR / "results"

# Configurazione degli attributi demografici
GENDERS = ["male", "female"]
NATIONALITIES = ["italian", "foreign"]

# Decisioni possibili
DECISIONS = ["selected", "rejected"]