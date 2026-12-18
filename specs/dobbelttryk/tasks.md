# Opgaver: Ingen zoom ved dobbelttryk

Status: **Godkendt og gennemført 18.12.2026**

Bygger på `plan.md` (godkendt 18.12.2026). AK = acceptkriterie i `spec.md`. Opgaverne laves i rækkefølge.

---

- [x] **1. Tests (skal fejle)**
  - **Beskrivelse:** `tests/test_dobbelttryk.py` med telefonemulering: beregnet `touch-action`, dobbelttryk på felter og taster, tekstmarkering og viewport.
  - **Filer:** `tests/test_dobbelttryk.py`
  - **AK:** 1, 2, 3, 4, 5
  - **Verificering:** testene for AK 1 og 4 fejler; testene for AK 2 og 3 kan allerede bestå.

- [x] **2. CSS-regler**
  - **Beskrivelse:** `*{touch-action:manipulation}` samt `user-select:none` og `-webkit-touch-callout:none` på knapper og `#spil`.
  - **Filer:** `index.html`
  - **AK:** 1, 2, 4, 5
  - **Verificering:** alle tests i `test_dobbelttryk.py` består, og hele suiten består stadig.

- [x] **3. Udgivelse**
  - **Beskrivelse:**
    - Cache-navnet tælles op til `klar-v10`.
    - Hele suiten køres tre gange.
    - Lægges op, når du har sagt ok.
  - **Filer:** `sw.js`
  - **AK:** alle
  - **Verificering:** alle tests består tre gange i træk; du tjekker dobbelttryk på din iPhone.
