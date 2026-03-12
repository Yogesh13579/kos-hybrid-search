# Break/Fix Log

## Scenario A: Semantic index mismatch
* [cite_start]**Inject**: Changed embedding model dimension[cite: 109].
* [cite_start]**Expected**: Dimension mismatch error or invalid results[cite: 110].
* [cite_start]**Fix**: Added startup validation (dimension + model name) and a try/except block in `main.py`[cite: 111].

## Scenario B: Schema migration break
* [cite_start]**Inject**: Modified SQLite schema without migration[cite: 113].
* [cite_start]**Expected**: API fails to write logs; dashboard breaks[cite: 114].
* [cite_start]**Fix**: Implemented `CREATE TABLE IF NOT EXISTS` for simple migration/recovery[cite: 115].