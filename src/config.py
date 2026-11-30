
from pathlib import Path

# Project paths
ROOT_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = ROOT_DIR / "data" / "raw"
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
OUTPUT_DIR = ROOT_DIR / "data" / "outputs"
REPORT_DIR = ROOT_DIR / "reports"

# Create folders if missing
for folder in [
    RAW_DIR,
    PROCESSED_DIR,
    OUTPUT_DIR,
    REPORT_DIR
]:
    folder.mkdir(parents=True, exist_ok=True)


# COGS assumptions by category.
# These are illustrative, not actual supplier costs.


DEFAULT_COST_RATIO = 0.65

# Illustrative category-level COGS assumptions.
# These are modeling assumptions, NOT actual historical Olist costs.
CATEGORY_COST_RATIOS = {
    "eletronicos": 0.72,
    "moveis_decoracao": 0.75,
    "fashion_bolsas_e_acessorios": 0.60,
    "beleza_saude": 0.50,
    "esporte_lazer": 0.65,
    "utilidades_domesticas": 0.65,
    "automotivo": 0.70,
    "informatica_acessorios": 0.75,
    "relogios_presentes": 0.55,
    "cama_mesa_banho": 0.68,
    "brinquedos": 0.60,
    "perfumaria": 0.50,
    "pet_shop": 0.62,
    "telefonia": 0.75,
    "ferramentas_jardim": 0.65,
    "cool_stuff": 0.70,
    "papelaria": 0.55,
    "bebes": 0.65,
    "consoles_games": 0.80,
    "pcs": 0.78,
    "audio": 0.70,
    "eletrodomesticos": 0.72,
    "eletroportateis": 0.68,
    "malas_acessorios": 0.62,
    "livros_interesse_geral": 0.55,
    "construcao_ferramentas_construcao": 0.70,
    "moveis_escritorio": 0.72,
    "alimentos": 0.65,
    "bebidas": 0.60,
    "instrumentos_musicais": 0.68
}

# Olist does not expose reliable historical
# promotional discount amounts.
BASELINE_DISCOUNT_RATE = 0.0

# Data quality settings
VALID_ORDER_STATUSES = ["delivered"]

MIN_QUANTITY = 1
MIN_PRICE = 0.01

# Simulation settings
LOW_MARGIN_THRESHOLD = 0.20
MAX_DISCOUNT_RATE = 0.10

# Currency
CURRENCY = "BRL"
