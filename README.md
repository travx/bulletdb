# BulletDB – Ballistic Coefficient Database

A replacement for the now-defunct shootforum.com bullet database.
Provides **G1 and G7 drag-model ballistic coefficients** for rifle and
handgun bullets compiled from manufacturer-published data.

## Covered manufacturers

| Manufacturer | Bullets |
|---|---|
| Sierra | MatchKing, Tipped MatchKing, GameKing, BlitzKing |
| Hornady | ELD-M, ELD-X, BTHP Match, V-MAX, A-MAX, SST, GMX, InterLock |
| Berger | Hybrid Target, VLD Target, VLD Hunting, Juggernaut |
| Nosler | RDF, Ballistic Tip, Custom Competition, AccuBond, Partition |
| Lapua | Scenar, Scenar-L, GB528, Mega |
| Barnes | TSX BT, LRX BT |
| Speer | Gold Dot |
| Lehigh Defense | Controlled Chaos |
| Federal | Gold Medal (factory ammo) |

## Installation

```
pip install .
```

Or run directly without installing:

```
PYTHONPATH=. python -m bulletdb.cli <command>
```

## Python API

```python
from bulletdb import BulletDB

db = BulletDB()

# Search by caliber and minimum G1 BC
results = db.search(caliber="6.5mm", min_bc_g1=0.55)
for b in results:
    print(b)

# Search by manufacturer and bullet type
results = db.search(manufacturer="Berger", bullet_type="Hybrid")

# Get bullets with highest G7 BC in .308
top = db.top_bc(caliber=".308", model="g7", n=5)

# Look up by numeric ID
b = db.get(15)
print(b.bc_g1, b.bc_g7)

# List all calibers and manufacturers
print(db.calibers)
print(db.manufacturers)
```

### `BulletDB.search()` parameters

| Parameter | Type | Description |
|---|---|---|
| `manufacturer` | str | Partial, case-insensitive match |
| `caliber` | str | Partial match, e.g. `".308"`, `"6.5mm"` |
| `min_weight_gr` / `max_weight_gr` | float | Weight range in grains |
| `bullet_type` | str | Type code partial match (e.g. `"HPBT"`, `"ELD"`) |
| `min_bc_g1` / `max_bc_g1` | float | G1 BC range |
| `min_bc_g7` / `max_bc_g7` | float | G7 BC range |
| `query` | str | Free-text search across all text fields |

## CLI

After installation the `bulletdb` command is available.

```
# Search for all 6.5mm bullets with G1 BC >= 0.55
bulletdb search --caliber 6.5mm --min-bc-g1 0.55

# Search by manufacturer
bulletdb search --manufacturer Hornady --caliber .308

# Free-text search
bulletdb search --query "Palma"

# Top 10 bullets by G1 BC
bulletdb top

# Top 5 .308 bullets by G7 BC
bulletdb top --caliber .308 --model g7 -n 5

# Look up a bullet by ID
bulletdb get 15

# List all available calibers
bulletdb list --calibers

# List all manufacturers
bulletdb list --manufacturers

# JSON output (pipe-friendly)
bulletdb search --caliber 6.5mm --json | jq '.[].bc_g1'
```

### Example output

```
   #  Manufacturer         Name                         Caliber    Weight  G1 BC     G7 BC   Type
----------------------------------------------------------------------------------------------------
   1  Berger               Hybrid Target                6.5mm      130gr  G1=0.562  G7=0.287  Hybrid
   2  Berger               VLD Target                   6.5mm      120gr  G1=0.515  G7=0.264  VLD
   3  Berger               VLD Target                   6.5mm      140gr  G1=0.612  G7=0.313  VLD
   4  Berger               Hybrid Target                6.5mm      140gr  G1=0.617  G7=0.315  Hybrid
   5  Hornady              ELD-M                        6.5mm      120gr  G1=0.510  G7=0.260  ELD-M
   6  Hornady              ELD-M                        6.5mm      140gr  G1=0.610  G7=0.315  ELD-M
   7  Hornady              ELD-X                        6.5mm      143gr  G1=0.625  G7=0.320  ELD-X
```

## Data file format

The database lives in `bulletdb/data/bullets.json`. Each entry:

```json
{
  "id": 15,
  "manufacturer": "Sierra",
  "name": "MatchKing HPBT",
  "caliber": ".308",
  "diameter_in": 0.308,
  "weight_gr": 175,
  "type": "MatchKing",
  "bc_g1": 0.505,
  "bc_g7": 0.264,
  "length_in": null,
  "notes": null
}
```

## Contributing new data

To add bullets, edit `bulletdb/data/bullets.json`. Use a unique `id`
(increment from the last entry), cite the manufacturer's published BC,
and open a pull request. The data schema and field descriptions are
documented at the top of the JSON file.

## Notes on BC values

- All G1 BC values are from manufacturer published data.
- G7 values are included where the manufacturer has published them;
  many older designs only have G1 data.
- BC values can vary slightly with muzzle velocity; manufacturer values
  are typically at or near transonic velocity unless noted.
- Lead-free (monolithic copper) bullets often have lower BC than
  equivalent-weight lead-core bullets due to longer bearing surface.

## License

Data is compiled from publicly available manufacturer specifications.
Code is provided under the MIT License.
