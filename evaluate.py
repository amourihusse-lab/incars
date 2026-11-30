import json, sqlite3, urllib.request, pathlib
URL = "https://raw.githubusercontent.com/gor3a/vehicle-makes-models/ad1d97654d7ac50b393bfeafad3b8b21f5f15657/data/vehicles.sqlite"
p = pathlib.Path("vehicles.sqlite")
urllib.request.urlretrieve(URL, p)
with sqlite3.connect("file:vehicles.sqlite?mode=ro", uri=True) as db:
    db.row_factory = sqlite3.Row
    assert db.execute("PRAGMA quick_check").fetchone()[0] == "ok"
    print("Counts:", {t: db.execute("SELECT COUNT(*) FROM "+t).fetchone()[0] for t in ("makes","models","generations","engines","engine_specs")})
    for make, model, year, hp in [("Volvo","V60",2020,190),("Škoda","Superb",2011,None),("Mazda","CX-3",2020,120)]:
        rows = db.execute("""SELECT m.name AS make, mo.name AS model, g.name AS generation, g.year_start, g.year_end, e.*
        FROM makes m JOIN models mo ON mo.make_id=m.id JOIN generations g ON g.model_id=mo.id JOIN engines e ON e.generation_id=g.id
        WHERE lower(m.name)=lower(?) AND lower(mo.name)=lower(?) AND (g.year_start IS NULL OR g.year_start<=? OR lower(m.name)='mazda') AND (g.year_end IS NULL OR g.year_end>=? OR lower(m.name)='mazda') AND (? IS NULL OR abs(e.power_hp-?)<=3)
        ORDER BY e.label LIMIT 50""",(make,model,year,year,hp,hp)).fetchall()
        print(json.dumps({"make":make,"model":model,"year":year,"candidate_count_returned":len(rows),"candidates":[dict(r) for r in rows]},ensure_ascii=False,indent=2))
        if not rows: print("No exact model candidates: inspect source naming before matching.")
