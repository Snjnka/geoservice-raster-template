
import numpy as np
import pandas as pd
import geopandas as gpd

from rasterio.features import shapes
from affine import Affine
from shapely.geometry import shape


NAME = "Мелкие пятна классов"
MAX_KM2 = 0.01  # 1 га


def extension(maps, card, result):
    """
    Для каждого класса последнего периода:
    число пятен площадью меньше MAX_KM2
    и доля площади класса в этих пятнах.
    """

    # Выбираем последний период
    period = sorted(maps, key=str)[-1]
    raster = maps[period]

    # Размер пикселя в метрах
    side = result["pixel_km2"] ** 0.5 * 1000

    rows = []

    # Перебираем все классы
    for code, name in enumerate(card["classes"]):

        # Маска текущего класса
        mask = (raster == code).astype("uint8")

        # Если класс отсутствует
        if not mask.any():
            rows.append({
                "класс": name,
                "мелких пятен": 0,
                "доля площади класса в них, %": 0.0
            })
            continue

        # Выделяем связные пятна класса
        polygons = [
            shape(geometry)
            for geometry, value in shapes(
                mask,
                mask=(mask == 1),
                transform=Affine(
                    side, 0, 0,
                    0, -side, 0
                ),
                connectivity=8
            )
            if value == 1
        ]

        # Площади пятен в км²
        areas = gpd.GeoSeries(polygons).area / 1e6

        # Отбираем мелкие пятна
        small = areas[areas < MAX_KM2]

        # Доля площади класса в мелких пятнах
        share = 100 * small.sum() / max(areas.sum(), 1e-9)

        rows.append({
            "класс": name,
            "мелких пятен": int(len(small)),
            "доля площади класса в них, %": round(float(share), 1)
        })

    # Итоговая таблица
    table = pd.DataFrame(rows)

    # Находим класс с наибольшей долей мелких пятен
    if not table.empty:
        worst = table.loc[
            table["доля площади класса в них, %"].idxmax()
        ]

        text = (
            f"Больше всего площади в мелких пятнах "
            f"у класса «{worst['класс']}»: "
            f"{worst['доля площади класса в них, %']} %"
        )
    else:
        text = "Нет данных для анализа классов"

    return {
        "name": NAME,
        "table": rows,
        "text": text.replace(".", ",")
    }
