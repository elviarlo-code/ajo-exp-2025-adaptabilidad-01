"""Serie Davis por fecha impresa (00:00 a 23:55), sin interpolación.

00:00 pertenece al día impreso para todas las variables. Si el reloj marca
el fin del intervalo, la lluvia y los extremos de esa marca describen los
cinco minutos previos. Confirmar zona horaria, convención y unidades con
el operador. Se conservan las unidades de exportación. Una estadística
diaria requiere 288 valores válidos de su propia columna.
"""
import csv
from collections import Counter
from datetime import datetime, timedelta
from itertools import groupby
from pathlib import Path
from statistics import mean
from math import isfinite

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/raw/clima/eeavif_25_clima.txt"
OUT = ROOT / "data/processed"
START = datetime(2025, 6, 16)
STOP = datetime(2025, 12, 6)
STEP = timedelta(minutes=5)
FIELDS = [
    ("temperatura_exterior_media", "Temp Out", mean),
    ("temperatura_exterior_minima", "Low Temp", min),
    ("temperatura_exterior_maxima", "Hi Temp", max),
    ("humedad_relativa_exterior_media", "Out Hum", mean),
    ("precipitacion_diaria", "Rain", sum),
]


def read_records():
    records = {}
    previous = None
    off_grid = Counter()
    duplicates = inversions = 0
    with SOURCE.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, delimiter="\t")
        header = [" ".join(s.strip() for s in pair).strip()
                  for pair in zip(next(rows), next(rows), strict=True)]
        required = ["Date", "Time", "Arc. Int."] + [f[1] for f in FIELDS]
        if any(header.count(name) != 1 for name in required):
            raise ValueError("Revisar encabezados Davis: " + repr(header))
        for row in rows:
            if not row:
                continue
            data = dict(zip(header, row, strict=True))
            stamp = datetime.strptime(data["Date"] + " " + data["Time"], "%d/%m/%y %H:%M")
            if not START <= stamp < STOP:
                continue
            if int(data["Arc. Int."]) != 5:
                raise ValueError(f"Intervalo o marca fuera de malla: {stamp}")
            inversions += previous is not None and stamp < previous
            previous = stamp
            if stamp in records:
                if row != records[stamp]:
                    raise ValueError(f"Duplicado discrepante: {stamp}; revisar el TXT")
                duplicates += 1
            records[stamp] = row
    print(f"Duplicados idénticos: {duplicates}. Inversiones temporales: {inversions}.")
    for stamp in list(records):
        if stamp.minute % 5:
            off_grid[stamp.date()] += 1
            print("Marca fuera de malla, excluida sin redondear:", stamp)
            del records[stamp]
    return records, header, off_grid


def write_csv(name, columns, rows):
    with (OUT / name).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(columns)
        writer.writerows(rows)


def main():
    records, header, off_grid = read_records()
    missing = []
    daily = []
    usable = Counter()
    states = Counter()
    columns = ["fecha", "dds", "intervalos_esperados", "intervalos_presentes",
               "marcas_fuera_de_malla", "cobertura_pct", "estado"]
    for name, _, _ in FIELDS:
        columns.extend([name, "n_" + name])
    for dds in range((STOP - START).days):
        day = START + timedelta(days=dds)
        samples = []
        for slot in range(288):
            stamp = day + slot * STEP
            if stamp in records:
                samples.append(records[stamp])
            else:
                missing.append(stamp)
        count = len(samples)
        state = "completo" if count == 288 else "parcial" if count else "sin registros"
        states[state] += 1
        result = [day.date(), dds, 288, count, off_grid[day.date()], round(100 * count / 288, 2), state]
        for name, key, aggregate in FIELDS:
            index = header.index(key)
            values = [float(row[index]) for row in samples if row[index].strip() not in ("", "---")]
            if not all(map(isfinite, values)):
                raise ValueError(f"Valor no finito en {key}, {day.date()}")
            complete = len(values) == 288
            usable[name] += complete
            result.extend([round(aggregate(values), 3) if complete else "NA", len(values)])
        daily.append(result)
    gaps = []
    for _, group in groupby(enumerate(missing), key=lambda item: item[1] - item[0] * STEP):
        timestamps = [stamp for _, stamp in group]
        gaps.append([timestamps[0].isoformat(timespec="minutes"),
                     timestamps[-1].isoformat(timespec="minutes"),
                     len(timestamps), 5 * len(timestamps)])
    assert len(records) + sum(row[2] for row in gaps) == len(daily) * 288
    OUT.mkdir(parents=True, exist_ok=True)
    write_csv("clima_diario_ajo_2025.csv", columns, daily)
    write_csv("clima_vacios_ajo_2025.csv", ["inicio_ausente", "fin_ausente",
              "intervalos_faltantes", "duracion_minutos"], gaps)
    print(len(records), "presentes;", len(missing), "ausentes;", len(gaps), "tramos")
    print(dict(states), dict(usable))


if __name__ == "__main__":
    main()
