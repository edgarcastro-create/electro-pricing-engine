from pathlib import Path

import polars as pl

CATALOG_PATH = Path("configs/catalog.csv")

# Multiplicadores de costo y márgenes mínimos según nivel de marca
TIER_MULTIPLIER = {"premium": 1.35, "standard": 1.00, "economy": 0.78}
MIN_MARGIN_BY_CATEGORY = {
    "cables": 0.14,
    "protecciones": 0.22,
    "iluminacion_led": 0.28,
    "canalizacion": 0.30,
}


def _make_row(
    sku_id: str,
    name: str,
    category: str,
    subcategory: str,
    brand: str,
    brand_tier: str,
    unit: str,
    is_kvi: bool,
    base_cost_usd: float,
    meli_query: str,
    weights: tuple[float, float, float, float],
) -> dict:
    w_copper, w_aluminum, w_usd_fx, w_local_ars = weights
    return {
        "sku_id": sku_id,
        "name": name,
        "category": category,
        "subcategory": subcategory,
        "brand": brand,
        "brand_tier": brand_tier,
        "unit_of_measure": unit,
        "is_kvi": is_kvi,
        "base_cost_usd": round(base_cost_usd, 2),
        "min_margin_pct": MIN_MARGIN_BY_CATEGORY[category],
        "w_copper": w_copper,
        "w_aluminum": w_aluminum,
        "w_usd_fx": w_usd_fx,
        "w_local_ars": w_local_ars,
        "meli_query": meli_query,
    }


def build_cables() -> list[dict]:
    rows = []
    brands = [
        ("PRY", "Prysmian", "premium"),
        ("IMS", "IMSA", "standard"),
        ("ARG", "Argenplas", "economy"),
    ]
    weights = (0.65, 0.00, 0.20, 0.15)

    # 1. Cables Unipolares (Rollo 100m)
    unipolares = [
        ("1.5mm", 24.0, True),
        ("2.5mm", 38.0, True),
        ("4mm", 60.0, True),
        ("6mm", 88.0, False),
    ]
    for code, brand, tier in brands:
        mult = TIER_MULTIPLIER[tier]
        for sec, cost, is_kvi in unipolares:
            sec_id = sec.replace(".", "").replace("mm", "")
            rows.append(
                _make_row(
                    sku_id=f"CBL-UNI-{code}-{sec_id}",
                    name=f"Cable Unipolar {sec} {brand} Rollo 100m",
                    category="cables",
                    subcategory="unipolar",
                    brand=brand,
                    brand_tier=tier,
                    unit="rollo_100m",
                    is_kvi=is_kvi,
                    base_cost_usd=cost * mult,
                    meli_query=f"cable unipolar {sec} {brand.lower()} 100 metros",
                    weights=weights,
                )
            )

    # 2. Cables Subterráneos (Rollo 50m)
    subterraneos = [("2x2.5mm", 52.0), ("3x2.5mm", 68.0), ("3x4mm", 102.0)]
    for code, brand, tier in brands:
        mult = TIER_MULTIPLIER[tier]
        for spec, cost in subterraneos:
            spec_id = spec.replace(".", "").replace("mm", "").upper()
            rows.append(
                _make_row(
                    sku_id=f"CBL-SUB-{code}-{spec_id}",
                    name=f"Cable Subterraneo {spec} {brand} Rollo 50m",
                    category="cables",
                    subcategory="subterraneo",
                    brand=brand,
                    brand_tier=tier,
                    unit="rollo_50m",
                    is_kvi=(spec == "3x2.5mm"),
                    base_cost_usd=cost * mult,
                    meli_query=f"cable subterraneo {spec} {brand.lower()} 50 metros",
                    weights=weights,
                )
            )

    # 3. Cables Taller TPR (Rollo 50m)
    tpr_specs = [("2x1.5mm", 29.0), ("2x2.5mm", 44.0), ("3x2.5mm", 58.0)]
    for code, brand, tier in brands:
        mult = TIER_MULTIPLIER[tier]
        for spec, cost in tpr_specs:
            spec_id = spec.replace(".", "").replace("mm", "").upper()
            rows.append(
                _make_row(
                    sku_id=f"CBL-TPR-{code}-{spec_id}",
                    name=f"Cable Taller TPR {spec} {brand} Rollo 50m",
                    category="cables",
                    subcategory="taller_tpr",
                    brand=brand,
                    brand_tier=tier,
                    unit="rollo_50m",
                    is_kvi=False,
                    base_cost_usd=cost * mult,
                    meli_query=f"cable tipo taller tpr {spec} {brand.lower()}",
                    weights=weights,
                )
            )
    return rows


def build_protecciones() -> list[dict]:
    rows = []
    brands_all = [
        ("SCH", "Schneider", "premium"),
        ("ABB", "ABB", "premium"),
        ("SIC", "Sica", "standard"),
        ("BAW", "Baw", "economy"),
    ]
    weights = (0.15, 0.00, 0.70, 0.15)

    # 1. Térmicas Bipolares
    bipolares = [
        ("2x10A", 5.8, False),
        ("2x16A", 6.0, True),
        ("2x20A", 6.2, True),
        ("2x25A", 6.5, True),
        ("2x32A", 7.0, False),
        ("2x40A", 7.8, False),
    ]
    for code, brand, tier in brands_all:
        mult = TIER_MULTIPLIER[tier]
        for amp, cost, is_kvi in bipolares:
            rows.append(
                _make_row(
                    sku_id=f"PRO-TER-{code}-{amp}",
                    name=f"Llave Termica Bipolar {amp} {brand}",
                    category="protecciones",
                    subcategory="termica_bipolar",
                    brand=brand,
                    brand_tier=tier,
                    unit="unidad",
                    is_kvi=is_kvi,
                    base_cost_usd=cost * mult,
                    meli_query=f"llave termica bipolar {amp} {brand.lower()}",
                    weights=weights,
                )
            )

    # 2. Térmicas Tetrapolares
    tetrapolares = [("4x25A", 14.5), ("4x32A", 15.5), ("4x40A", 17.0)]
    for code, brand, tier in brands_all[:3]:
        mult = TIER_MULTIPLIER[tier]
        for amp, cost in tetrapolares:
            rows.append(
                _make_row(
                    sku_id=f"PRO-TER-{code}-{amp}",
                    name=f"Llave Termica Tetrapolar {amp} {brand}",
                    category="protecciones",
                    subcategory="termica_tetrapolar",
                    brand=brand,
                    brand_tier=tier,
                    unit="unidad",
                    is_kvi=False,
                    base_cost_usd=cost * mult,
                    meli_query=f"termica tetrapolar {amp} {brand.lower()}",
                    weights=weights,
                )
            )

    # 3. Disyuntores Diferenciales
    disyuntores = [("2x25A", 18.0, True), ("2x40A", 21.0, True), ("4x40A", 29.0, False)]
    for code, brand, tier in brands_all:
        mult = TIER_MULTIPLIER[tier]
        for amp, cost, is_kvi in disyuntores:
            rows.append(
                _make_row(
                    sku_id=f"PRO-DIS-{code}-{amp}",
                    name=f"Disyuntor Diferencial {amp} 30mA {brand}",
                    category="protecciones",
                    subcategory="disyuntor",
                    brand=brand,
                    brand_tier=tier,
                    unit="unidad",
                    is_kvi=is_kvi,
                    base_cost_usd=cost * mult,
                    meli_query=f"disyuntor diferencial {amp} 30ma {brand.lower()}",
                    weights=weights,
                )
            )

    # 4. Protectores de Tensión Riel DIN
    prot_brands = [
        ("SCH", "Schneider", "premium"),
        ("SIC", "Sica", "standard"),
        ("BAW", "Baw", "economy"),
    ]
    for code, brand, tier in prot_brands:
        mult = TIER_MULTIPLIER[tier]
        for amp, cost in [("40A", 16.0), ("63A", 19.5)]:
            rows.append(
                _make_row(
                    sku_id=f"PRO-TEN-{code}-{amp}",
                    name=f"Protector de Tension Monofasico DIN {amp} {brand}",
                    category="protecciones",
                    subcategory="protector_tension",
                    brand=brand,
                    brand_tier=tier,
                    unit="unidad",
                    is_kvi=(amp == "40A"),
                    base_cost_usd=cost * mult,
                    meli_query=f"protector tension riel din {amp} {brand.lower()}",
                    weights=weights,
                )
            )
    return rows


def build_iluminacion() -> list[dict]:
    rows = []
    brands = [
        ("PHI", "Philips", "premium"),
        ("MAC", "Macroled", "standard"),
        ("CAN", "Candela", "economy"),
    ]
    weights = (0.00, 0.15, 0.65, 0.20)

    # 1. Pack x10 Lámparas Bulbo LED
    bulbos = [
        ("9W-FRIA", "9W Luz Fria", 11.0, True),
        ("9W-CAL", "9W Luz Calida", 11.0, False),
        ("12W-FRIA", "12W Luz Fria", 13.5, True),
        ("15W-FRIA", "15W Luz Fria", 16.0, False),
    ]
    for code, brand, tier in brands:
        mult = TIER_MULTIPLIER[tier]
        for spec_id, label, cost, is_kvi in bulbos:
            rows.append(
                _make_row(
                    sku_id=f"LED-BUL-{code}-{spec_id}",
                    name=f"Pack x10 Lampara LED {label} {brand}",
                    category="iluminacion_led",
                    subcategory="bulbo_led",
                    brand=brand,
                    brand_tier=tier,
                    unit="pack_10u",
                    is_kvi=is_kvi,
                    base_cost_usd=cost * mult,
                    meli_query=f"pack 10 lampara led {label.lower()} {brand.lower()}",
                    weights=weights,
                )
            )

    # 2. Paneles LED
    paneles = [
        ("18W-RED", "18W Redondo", 6.5),
        ("24W-CUA", "24W Cuadrado", 9.0),
        ("36W-60X60", "36W 60x60cm", 19.0),
    ]
    for code, brand, tier in brands:
        mult = TIER_MULTIPLIER[tier]
        for spec_id, label, cost in paneles:
            rows.append(
                _make_row(
                    sku_id=f"LED-PAN-{code}-{spec_id}",
                    name=f"Panel Plafon LED {label} {brand}",
                    category="iluminacion_led",
                    subcategory="panel_led",
                    brand=brand,
                    brand_tier=tier,
                    unit="unidad",
                    is_kvi=(spec_id == "18W-RED"),
                    base_cost_usd=cost * mult,
                    meli_query=f"panel plafon led {label.lower()} {brand.lower()}",
                    weights=weights,
                )
            )

    # 3. Reflectores LED Exterior IP65
    reflectores = [("30W", 7.5), ("50W", 10.5), ("100W", 19.5), ("200W", 36.0)]
    for code, brand, tier in brands:
        mult = TIER_MULTIPLIER[tier]
        for watt, cost in reflectores:
            rows.append(
                _make_row(
                    sku_id=f"LED-REF-{code}-{watt}",
                    name=f"Reflector LED Exterior {watt} IP65 {brand}",
                    category="iluminacion_led",
                    subcategory="reflector_led",
                    brand=brand,
                    brand_tier=tier,
                    unit="unidad",
                    is_kvi=(watt == "50W"),
                    base_cost_usd=cost * mult,
                    meli_query=f"reflector led {watt.lower()} exterior {brand.lower()}",
                    weights=(0.00, 0.25, 0.60, 0.15),
                )
            )

    # 4. Pack x10 Tubos LED 18W 120cm
    for code, brand, tier in brands:
        mult = TIER_MULTIPLIER[tier]
        for spec_id, label in [("FRIA", "Luz Fria"), ("NEUT", "Luz Neutra")]:
            rows.append(
                _make_row(
                    sku_id=f"LED-TUB-{code}-18W-{spec_id}",
                    name=f"Pack x10 Tubo LED 18W 120cm {label} {brand}",
                    category="iluminacion_led",
                    subcategory="tubo_led",
                    brand=brand,
                    brand_tier=tier,
                    unit="pack_10u",
                    is_kvi=(spec_id == "FRIA"),
                    base_cost_usd=26.0 * mult,
                    meli_query=f"pack 10 tubo led 18w 120cm {brand.lower()}",
                    weights=weights,
                )
            )
    return rows


def build_canalizacion() -> list[dict]:
    rows = []
    weights = (0.05, 0.00, 0.35, 0.60)

    # 1. Conjuntos de Llave Armada (Pack x5)
    llave_brands = [
        ("CAM", "Cambre", "premium"),
        ("JEL", "Jeluz", "standard"),
        ("KAL", "Kalop", "economy"),
    ]
    for code, brand, tier in llave_brands:
        mult = TIER_MULTIPLIER[tier]
        for spec_id, label, cost in [
            ("PYT", "Punto y Toma", 14.0),
            ("2TM", "Doble Toma", 15.0),
        ]:
            rows.append(
                _make_row(
                    sku_id=f"CAN-LLA-{code}-{spec_id}",
                    name=f"Pack x5 Bastidor Tapa {label} {brand}",
                    category="canalizacion",
                    subcategory="llaves_modulos",
                    brand=brand,
                    brand_tier=tier,
                    unit="pack_5u",
                    is_kvi=False,
                    base_cost_usd=cost * mult,
                    meli_query=f"llave armada {label.lower()} {brand.lower()}",
                    weights=weights,
                )
            )

    # 2. Tableros Gabinetes DIN
    tab_brands = [
        ("GEN", "Genrod", "premium"),
        ("SIC", "Sica", "standard"),
        ("KAL", "Kalop", "economy"),
    ]
    for code, brand, tier in tab_brands:
        mult = TIER_MULTIPLIER[tier]
        for bocas, cost in [("4B", 7.0), ("8B", 11.0), ("12B", 15.0), ("24B", 26.0)]:
            n_bocas = bocas.replace("B", "")
            rows.append(
                _make_row(
                    sku_id=f"CAN-TAB-{code}-{bocas}",
                    name=f"Caja Tablero DIN Embutir {n_bocas} Bocas {brand}",
                    category="canalizacion",
                    subcategory="tableros",
                    brand=brand,
                    brand_tier=tier,
                    unit="unidad",
                    is_kvi=(bocas == "8B"),
                    base_cost_usd=cost * mult,
                    meli_query=f"tablero caja din {n_bocas} bocas {brand.lower()}",
                    weights=weights,
                )
            )

    # 3. Cajas Estancas IP65
    for code, brand, tier in [("GEN", "Genrod", "premium"), ("ROK", "Rok", "standard")]:
        mult = TIER_MULTIPLIER[tier]
        for dim, cost in [("115X115", 5.0), ("150X110", 6.5), ("220X170", 11.5)]:
            rows.append(
                _make_row(
                    sku_id=f"CAN-EST-{code}-{dim}",
                    name=f"Caja Estanca Derivacion IP65 {dim.lower()} {brand}",
                    category="canalizacion",
                    subcategory="cajas_estancas",
                    brand=brand,
                    brand_tier=tier,
                    unit="unidad",
                    is_kvi=False,
                    base_cost_usd=cost * mult,
                    meli_query=f"caja estanca ip65 {dim.lower()} {brand.lower()}",
                    weights=weights,
                )
            )

    # 4. Caño Corrugado Ignífugo (Rollo 25m)
    for code, brand, tier in [("SIC", "Sica", "standard"), ("KAL", "Kalop", "economy")]:
        mult = TIER_MULTIPLIER[tier]
        for spec_id, label, cost in [
            ("34", "3/4 pulgada", 8.5),
            ("78", "7/8 pulgada", 10.5),
            ("1P", "1 pulgada", 13.0),
        ]:
            rows.append(
                _make_row(
                    sku_id=f"CAN-COR-{code}-{spec_id}",
                    name=f"Cano Corrugado Ignifugo {label} Rollo 25m {brand}",
                    category="canalizacion",
                    subcategory="corrugado",
                    brand=brand,
                    brand_tier=tier,
                    unit="rollo_25m",
                    is_kvi=False,
                    base_cost_usd=cost * mult,
                    meli_query=f"cano corrugado {label} 25 metros {brand.lower()}",
                    weights=(0.00, 0.00, 0.30, 0.70),
                )
            )

    # 5. Cinta Aisladora PVC 20m (Pack x10)
    for code, brand, tier in [("3M", "3M", "premium"), ("TAC", "Tacsa", "standard")]:
        mult = TIER_MULTIPLIER[tier]
        for spec_id, color in [("NEG", "Negra"), ("COL", "Colores")]:
            rows.append(
                _make_row(
                    sku_id=f"CAN-CIN-{code}-{spec_id}",
                    name=f"Pack x10 Cinta Aisladora PVC 20m {color} {brand}",
                    category="canalizacion",
                    subcategory="cintas",
                    brand=brand,
                    brand_tier=tier,
                    unit="pack_10u",
                    is_kvi=(spec_id == "NEG"),
                    base_cost_usd=12.0 * mult,
                    meli_query=f"pack 10 cinta aisladora 20 metros {brand.lower()}",
                    weights=(0.00, 0.00, 0.40, 0.60),
                )
            )
    return rows


def generate_catalog() -> pl.DataFrame:
    rows = (
        build_cables()
        + build_protecciones()
        + build_iluminacion()
        + build_canalizacion()
    )
    df = pl.DataFrame(rows)

    # Verificación rápida de integridad: sin IDs duplicados y pesos suman 1.0
    assert df["sku_id"].n_unique() == len(df), "Hay SKU IDs duplicados"
    weight_sum = df["w_copper"] + df["w_aluminum"] + df["w_usd_fx"] + df["w_local_ars"]
    assert ((weight_sum - 1.0).abs() < 1e-6).all(), "Los pesos de costo deben sumar 1.0"

    CATALOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.write_csv(CATALOG_PATH)
    return df


if __name__ == "__main__":
    catalog = generate_catalog()
    print(f"Catálogo generado con éxito en {CATALOG_PATH} ({len(catalog)} SKUs)\n")
    print(catalog.group_by("category").len().sort("category"))
    print("\nPrimeros 5 productos:")
    print(catalog.select(["sku_id", "name", "brand_tier", "is_kvi", "base_cost_usd"]).head(5))
