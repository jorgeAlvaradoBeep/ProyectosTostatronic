#!/usr/bin/env python3
# ============================================================
#  Genera la lista de alimentos del MODO COCINA
#  Desarrollado por Tostatronic - Ing. Jorge Alvarado
# ============================================================
#  Uso:
#      python docs/herramientas/generar_alimentos.py [carpeta_con_los_csv]
#
#  Ningun valor nutrimental se escribe a mano: las calorias salen de la
#  base publica "SR Legacy" (abril de 2018) de USDA FoodData Central, del
#  Departamento de Agricultura de los Estados Unidos. Aqui solo se elige
#  QUE alimentos van (por su numero FDC) y como se llaman en espanol.
#
#  Si no se da la carpeta, la base (6 MB) se descarga de
#  https://fdc.nal.usda.gov/download-datasets y se guarda en la carpeta
#  temporal del sistema para la siguiente vez.
#
#  Escribe:
#      Bascula_Multiusos/alimentos.h   la lista, embebida en el firmware
#      docs/ALIMENTOS.md               la misma lista con su numero FDC y
#                                      el nombre original, para revisarla
#
#  Para agregar un alimento: buscalo en https://fdc.nal.usda.gov (tipo de
#  dato "SR Legacy"), copia su "FDC ID" y agrega un renglon abajo. Solo
#  alimentos EN CRUDO o tal como se compran: el modo cocina estima las
#  calorias antes de cocinar. Que no sean muchos: la lista viaja completa
#  al telefono.
# ============================================================

import csv, hashlib, io, json, os, sys, tempfile, urllib.request, zipfile

URL = "https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_csv_2018-04.zip"
CARPETA_ZIP = "FoodData_Central_sr_legacy_food_csv_2018-04"
ENERGIA_KCAL = "1008"   # id del nutriente "Energy (kcal)" en FoodData Central

FUENTE = "USDA FoodData Central, base SR Legacy (abril de 2018)"
ORGANISMO = "Departamento de Agricultura de los Estados Unidos (USDA)"
SITIO = "fdc.nal.usda.gov"

# (grupo, nombre en la pagina, FDC ID)
ALIMENTOS = [
    ("Carnes y aves", "Pollo, pechuga sin piel", 171077),
    ("Carnes y aves", "Pollo, pechuga con piel", 171474),
    ("Carnes y aves", "Pollo, muslo sin piel", 173627),
    ("Carnes y aves", "Pollo, muslo con piel", 172385),
    ("Carnes y aves", "Pollo, pierna con piel", 172373),
    ("Carnes y aves", "Pavo, pechuga sin piel", 171098),
    ("Carnes y aves", "Pavo molido", 171505),
    ("Carnes y aves", "Res molida 80/20", 174036),
    ("Carnes y aves", "Res molida 90/10", 174030),
    ("Carnes y aves", "Res, bistec de pulpa (magro)", 171743),
    ("Carnes y aves", "Res, falda", 169563),
    ("Carnes y aves", "Res, hígado", 169451),
    ("Carnes y aves", "Cerdo, lomo", 167818),
    ("Carnes y aves", "Cerdo, pierna", 168222),
    ("Carnes y aves", "Cerdo, costilla", 167853),
    ("Carnes y aves", "Cerdo molido", 167902),

    ("Pescados y mariscos", "Tilapia (mojarra)", 175176),
    ("Pescados y mariscos", "Huachinango", 173698),
    ("Pescados y mariscos", "Atún fresco (aleta amarilla)", 175159),
    ("Pescados y mariscos", "Salmón de granja", 175167),
    ("Pescados y mariscos", "Camarón", 175179),
    ("Pescados y mariscos", "Pulpo", 174218),

    ("Huevo y lácteos", "Huevo entero", 171287),
    ("Huevo y lácteos", "Leche entera", 171265),
    ("Huevo y lácteos", "Leche semidescremada (2 %)", 171267),
    ("Huevo y lácteos", "Yogur natural entero", 171284),
    ("Huevo y lácteos", "Queso fresco", 172223),
    ("Huevo y lácteos", "Queso asadero", 173437),
    ("Huevo y lácteos", "Queso chihuahua", 173438),
    ("Huevo y lácteos", "Crema ácida", 171257),
    ("Huevo y lácteos", "Mantequilla sin sal", 173430),

    ("Cereales y leguminosas (secos)", "Arroz blanco", 169756),
    ("Cereales y leguminosas (secos)", "Arroz integral", 169703),
    ("Cereales y leguminosas (secos)", "Frijol negro", 173734),
    ("Cereales y leguminosas (secos)", "Frijol pinto", 175199),
    ("Cereales y leguminosas (secos)", "Lenteja", 172420),
    ("Cereales y leguminosas (secos)", "Garbanzo", 173756),
    ("Cereales y leguminosas (secos)", "Haba seca", 175205),
    ("Cereales y leguminosas (secos)", "Avena", 169705),
    ("Cereales y leguminosas (secos)", "Pasta seca", 169736),
    ("Cereales y leguminosas (secos)", "Harina de trigo", 168894),
    ("Cereales y leguminosas (secos)", "Maíz blanco en grano", 168920),
    ("Cereales y leguminosas (secos)", "Amaranto", 170682),
    ("Cereales y leguminosas (secos)", "Quinoa", 168874),

    ("Verduras", "Papa con cáscara", 170026),
    ("Verduras", "Camote", 168482),
    ("Verduras", "Zanahoria", 170393),
    ("Verduras", "Jitomate", 170457),
    ("Verduras", "Tomate verde (tomatillo)", 168566),
    ("Verduras", "Cebolla", 170000),
    ("Verduras", "Ajo", 169230),
    ("Verduras", "Brócoli", 170379),
    ("Verduras", "Coliflor", 169986),
    ("Verduras", "Espinaca", 168462),
    ("Verduras", "Acelga", 169991),
    ("Verduras", "Calabacita", 169291),
    ("Verduras", "Calabaza de Castilla", 168448),
    ("Verduras", "Chayote", 170402),
    ("Verduras", "Nopal", 168571),
    ("Verduras", "Ejote", 169961),
    ("Verduras", "Chícharo", 170419),
    ("Verduras", "Elote (grano tierno)", 169998),
    ("Verduras", "Pepino con cáscara", 168409),
    ("Verduras", "Lechuga romana", 169247),
    ("Verduras", "Col (repollo)", 169975),
    ("Verduras", "Apio", 169988),
    ("Verduras", "Betabel", 169145),
    ("Verduras", "Jícama", 170073),
    ("Verduras", "Champiñón", 169251),
    ("Verduras", "Chile jalapeño", 168576),
    ("Verduras", "Chile serrano", 169395),
    ("Verduras", "Pimiento morrón rojo", 170108),
    ("Verduras", "Pimiento morrón verde", 170427),
    ("Verduras", "Cilantro", 169997),

    ("Frutas", "Aguacate", 171705),
    ("Frutas", "Plátano", 173944),
    ("Frutas", "Manzana con cáscara", 171688),
    ("Frutas", "Pera", 169118),
    ("Frutas", "Naranja", 169097),
    ("Frutas", "Mandarina", 169105),
    ("Frutas", "Toronja", 174673),
    ("Frutas", "Limón", 168155),
    ("Frutas", "Mango", 169910),
    ("Frutas", "Papaya", 169926),
    ("Frutas", "Piña", 169124),
    ("Frutas", "Sandía", 167765),
    ("Frutas", "Melón", 169092),
    ("Frutas", "Fresa", 167762),
    ("Frutas", "Uva", 174683),
    ("Frutas", "Guayaba", 173044),
    ("Frutas", "Durazno", 169928),

    ("Otros", "Tortilla de maíz", 175036),
    ("Otros", "Aceite de oliva", 171413),
    ("Otros", "Aceite de canola", 172336),
    ("Otros", "Azúcar", 169655),
    ("Otros", "Miel de abeja", 169640),
    ("Otros", "Almendra", 170567),
    ("Otros", "Nuez pecana", 170182),
    ("Otros", "Nuez de Castilla", 170187),
    ("Otros", "Cacahuate", 172430),
]

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.normpath(os.path.join(AQUI, "..", ".."))


def carpeta_de_datos():
    if len(sys.argv) > 1:
        return sys.argv[1]
    destino = os.path.join(tempfile.gettempdir(), "usda_sr_legacy")
    carpeta = os.path.join(destino, CARPETA_ZIP)
    if not os.path.exists(os.path.join(carpeta, "food.csv")):
        print("Descargando la base SR Legacy de USDA (6 MB)...")
        with urllib.request.urlopen(URL, timeout=120) as r:
            datos = r.read()
        zipfile.ZipFile(io.BytesIO(datos)).extractall(destino)
    return carpeta


def leer(carpeta):
    ids = {str(a[2]) for a in ALIMENTOS}
    nombres, kcal = {}, {}
    with open(os.path.join(carpeta, "food.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["fdc_id"] in ids:
                nombres[r["fdc_id"]] = r["description"]
    with open(os.path.join(carpeta, "food_nutrient.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["nutrient_id"] == ENERGIA_KCAL and r["fdc_id"] in ids:
                kcal[r["fdc_id"]] = float(r["amount"])
    return nombres, kcal


def numero(v):
    return int(v) if float(v).is_integer() else round(v, 1)


def main():
    nombres, kcal = leer(carpeta_de_datos())

    faltan = [a for a in ALIMENTOS if str(a[2]) not in nombres or str(a[2]) not in kcal]
    if faltan:
        for a in faltan:
            print("NO esta en la base (o no trae calorias):", a)
        sys.exit(1)
    if len({a[1] for a in ALIMENTOS}) != len(ALIMENTOS) or len({a[2] for a in ALIMENTOS}) != len(ALIMENTOS):
        print("Hay un nombre o un FDC ID repetido.")
        sys.exit(1)

    grupos = []
    for g, _, _ in ALIMENTOS:
        if g not in grupos:
            grupos.append(g)
    lista = [[grupos.index(g), nombre, numero(kcal[str(fdc)])] for g, nombre, fdc in ALIMENTOS]

    cuerpo = {"fuente": FUENTE, "organismo": ORGANISMO, "sitio": SITIO, "grupos": grupos, "a": lista}
    # La version es una huella del contenido: si la lista cambia, el
    # telefono se da cuenta y reemplaza la copia que tenia guardada.
    huella = hashlib.sha1(json.dumps(cuerpo, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:8]
    texto = json.dumps({"v": huella, **cuerpo}, ensure_ascii=False, separators=(",", ":"))
    if ')JSON"' in texto:
        sys.exit("La lista no puede contener el cierre del literal de C++.")

    ruta_h = os.path.join(RAIZ, "Bascula_Multiusos", "alimentos.h")
    with open(ruta_h, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"""/*
 * ============================================================
 *  ALIMENTOS DEL MODO COCINA  -  ARCHIVO GENERADO, NO EDITAR
 *  Desarrollado por Tostatronic - Ing. Jorge Alvarado
 * ============================================================
 *
 *  Lo escribe docs/herramientas/generar_alimentos.py. Para agregar o
 *  quitar alimentos, edita la lista de ese script y vuelve a correrlo.
 *
 *  Calorias (kcal) por cada 100 g de parte comestible, EN CRUDO.
 *  Fuente: {FUENTE},
 *  {ORGANISMO}. {SITIO}
 *  El numero FDC de cada alimento esta en docs/ALIMENTOS.md.
 *
 *  Cada alimento es [grupo, nombre, kcal por 100 g].
 *  {len(lista)} alimentos, {len(texto.encode("utf-8"))} bytes.
 * ============================================================
 */

#pragma once
#include <Arduino.h>

#define ALIMENTOS_VERSION  "{huella}"

const char ALIMENTOS_JSON[] PROGMEM = R"JSON({texto})JSON";
""")

    ruta_md = os.path.join(RAIZ, "docs", "ALIMENTOS.md")
    with open(ruta_md, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"""# Alimentos del modo cocina

Archivo generado por `docs/herramientas/generar_alimentos.py` (no lo edites a mano).

- **Fuente:** {FUENTE}, {ORGANISMO}.
  <https://{SITIO}>
- **Qué es cada número:** kilocalorías por cada 100 g de **parte comestible, en crudo**
  (sin cáscara, hueso ni semilla), antes de cocinar o preparar.
- **Son estimaciones.** El valor real cambia con la variedad, la madurez, el corte y la
  grasa de cada pieza. No sustituye la orientación de un profesional de la salud.
- Cada renglón se puede comprobar en `https://{SITIO}/food-details/<FDC ID>/nutrients`.
- Versión de la lista: `{huella}` · {len(lista)} alimentos.

""")
        for i, g in enumerate(grupos):
            f.write(f"## {g}\n\n| Alimento | kcal / 100 g | FDC ID | Nombre en la base de USDA |\n|---|---:|---:|---|\n")
            for (gi, nombre, k), (_, _, fdc) in zip(lista, ALIMENTOS):
                if gi == i:
                    f.write(f"| {nombre} | {k} | {fdc} | {nombres[str(fdc)]} |\n")
            f.write("\n")

    print(f"{len(lista)} alimentos, version {huella}, {len(texto.encode('utf-8'))} bytes")
    print("  ", os.path.relpath(ruta_h, RAIZ))
    print("  ", os.path.relpath(ruta_md, RAIZ))


if __name__ == "__main__":
    main()
