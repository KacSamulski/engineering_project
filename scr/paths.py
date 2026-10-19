from pathlib import Path

# Ścieżki liczone od położenia tego pliku, więc działają niezależnie
# od katalogu, z którego uruchamiamy aplikację lub notebook
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
STMF_CSV = DATA / 'POLstmfout.csv'
