# Собственная функция: основной класс в поясах удалённости от центра области (для демонстрационной темы – застройка).
import numpy as np                                                          # Массивы карт классов.
import pandas as pd                                                         # Таблица пикселей и сводка по поясам.


NAME = "Плотность границ и длина береговой линии"
WATER = "вода"


def extension(maps, card, result):
    """Длина границ между классами на 1 км² области и длина береговой линии – за каждый период."""
    side_km = result["pixel_km2"] ** 0.5
    water = card["classes"].index(WATER)
    table = []

    for period in sorted(maps, key=str):
        m = maps[period]
        pairs = [
            (m[:, 1:], m[:, :-1]),
            (m[1:, :], m[:-1, :])
        ]

        edges = sum(
            ((a != b) & (a >= 0) & (b >= 0)).sum()
            for a, b in pairs
        )

        coast = sum(
            (((a == water) != (b == water)) & (a >= 0) & (b >= 0)).sum()
            for a, b in pairs
        )

        area = (m >= 0).sum() * result["pixel_km2"]

        table.append({
            "период": str(period),
            "границ, км на 1 км²": round(float(edges * side_km / area), 1),
            "береговая линия, км": round(float(coast * side_km), 1)
        })

    last = table[-1]

    text = (
        f"Плотность границ классов в периоде {last['период']}: "
        f"{last['границ, км на 1 км²']} км на 1 км², "
        f"береговая линия – {last['береговая линия, км']} км"
    )

    return {
        "name": NAME,
        "table": table,
        "text": text.replace(".", ",")
    }
