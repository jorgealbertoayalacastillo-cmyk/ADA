#Codigo meramente funcional en google colab.
import csv, time, sys, os

def leer_csv(nom_arch):
    with open(nom_arch, mode='r', newline='', encoding='utf-8') as f:
        r = csv.reader(f)
        headers = next(r)
        rows = list(r)
    return headers, rows

def encontrar_indices(headers):
    low = [c.strip().lower() for c in headers]
    def idx_de(posibles):
        for p in posibles:
            if p in low:
                return low.index(p)
        raise ValueError(f"No se encontró ninguna de {posibles} en {headers}")
    idx_id = None
    try: idx_id = idx_de(["id","producto_id","identificador"])
    except ValueError: pass
    return {
        "id": idx_id,
        "nombre": idx_de(["nombre","name","producto"]),
        "calif":  idx_de(["calificación","calificacion","rating","estrellas"]),
        "precio": idx_de(["precio","price","valor"]),
    }

def to_float(s):
    if s is None: return float("nan")
    s = s.strip().replace("$","").replace(",","")
    try: return float(s)
    except ValueError: return float("nan")


def cmp_reg(a, b, i_cal, i_pre):
    ac, bc = to_float(a[i_cal]), to_float(b[i_cal])
    if ac != bc: return ac > bc
    return to_float(a[i_pre]) < to_float(b[i_pre])

def merge(left, right, i_cal, i_pre):
    i=j=0; res=[]
    while i < len(left) and j < len(right):
        if cmp_reg(left[i], right[j], i_cal, i_pre):
            res.append(left[i]); i+=1
        else:
            res.append(right[j]); j+=1
    res.extend(left[i:]); res.extend(right[j:])
    return res

def merge_sort(rows, i_cal, i_pre):
    if len(rows) <= 1: return rows
    mid = len(rows)//2
    return merge(merge_sort(rows[:mid], i_cal, i_pre),
                 merge_sort(rows[mid:], i_cal, i_pre),
                 i_cal, i_pre)

def mostrar_mejores(headers, rows_sorted, idxs, n=20):
    if not rows_sorted: return
    max_cal = to_float(rows_sorted[0][idxs["calif"]])
    best = [r for r in rows_sorted if to_float(r[idxs["calif"]]) == max_cal]
    print(f"\nMejores (calificación máxima = {max_cal:g}), hasta {n}:")
    for k, row in enumerate(best[:n], 1):
        id_txt = f"[id={row[idxs['id']]}] " if idxs["id"] is not None else ""
        print(f"{k:>2}. {id_txt}{row[idxs['nombre']]} | calif={row[idxs['calif']]} | precio={row[idxs['precio']]}")

def guardar_csv(headers, rows, ruta):
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(headers); w.writerows(rows)


def arg_csv_o_default(default="productos.csv"):

    for a in sys.argv[1:]:
        if a.startswith("-"):
            continue
        if a.lower().endswith(".csv"):
            return a
    return default

def resolver_ruta_csv(nom_arch):

    if os.path.exists(nom_arch):
        return nom_arch
    alt = os.path.join("/content", os.path.basename(nom_arch))
    if os.path.exists(alt):
        return alt
    cand = [f for f in os.listdir(".") if f.lower().endswith(".csv")]
    if len(cand) == 1:
        return cand[0]
    return None

def main():
    nom_arch = arg_csv_o_default("productos.csv")
    nom_arch = resolver_ruta_csv(nom_arch)
    if not nom_arch:
        print("No se encontró el CSV. Coloca un archivo llamado 'productos.csv' en /content "
              "o pasa la ruta explícita al ejecutar la celda.")
        return

    headers, rows = leer_csv(nom_arch)
    idxs = encontrar_indices(headers)

    t0 = time.time()
    rows_sorted = merge_sort(rows, idxs["calif"], idxs["precio"])
    t1 = time.time()

    print("\nMERGE SORT (Divide y Vencerás)")
    print(f"Archivo: {nom_arch}")
    print(f"Filas: {len(rows)}")
    print(f"Tiempo: {t1 - t0:.6f} s")


    mostrar_mejores(headers, rows_sorted, idxs, n=20)

    out_path = "/content/productos_ordenados.csv"
    guardar_csv(headers, rows_sorted, out_path)
    print(f"\nCSV ordenado guardado en: {out_path}")

    if rows_sorted:
        print("\nDetalle del #1:")
        for enc, val in zip(headers, rows_sorted[0]):
            print(f"{enc}: {val}")

if __name__ == "__main__":
    main()