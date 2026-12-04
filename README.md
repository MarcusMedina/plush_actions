# Hotel Continental

En liten bokningsdemo byggd med Python och [Bottle](https://bottlepy.org/).
Fyll i antal vuxna, barn under 15 och antal nätter, och få ett prisförslag
per rumstyp.

## Rum och priser

| Rum        | Kapacitet | Pris per natt |
| ---------- | --------- | ------------- |
| Enkelrum   | 1 person  | 795 kr        |
| Dubbelrum  | 2 personer| 1 495 kr      |
| Deluxerum  | 3 personer| 2 195 kr      |

## Regler

- Barn under 15 år får 50 % rabatt på sin plats.
- Klubbmedlemmar får 10 % rabatt på hela summan.
- Om sällskapet inte får plats i ett rum räknas antal rum som behövs ut.

## Kör

```bash
uv sync
uv run app.py
```

Öppna sedan <http://127.0.0.1:8080>.

Beroenden hanteras i `pyproject.toml` och låses i `uv.lock`.

## Tester

```bash
uv run pytest
```

Testerna ligger i `tests/` och kontrollerar både prislogiken i `hotel.py`
och webbappens routes i `app.py`. I CI krävs **100 %** täckning av raderna
och grenarna i `hotel.py` och `app.py` (`--cov-fail-under=100` i workflowet),
annars misslyckas körningen. `__main__`-blocket i `app.py` räknas inte.

Lokalt kan du köra en enskild testfil utan att täckningsgrinden slår till.
Vill du köra samma grind hemma:

```bash
uv run pytest --cov-fail-under=100
```

`tests/test_smoke.py` startar den riktiga servern i en subprocess och gör
HTTP-anrop mot den — en enkel e2e-kontroll av att appen faktiskt bootar.

## Filer

- `hotel.py` – prislogiken (ren Python, lätt att testa)
- `app.py` – Bottle-appen och routen
- `views/index.tpl` – HTML-mallen
- `static/style.css` – stilen
