# Собственная функция: основной класс в поясах удалённости от центра области (для демонстрационной темы – застройка).
import numpy as np                                                          # Массивы карт классов.
import pandas as pd                                                         # Таблица пикселей и сводка по поясам.


NAME = "Мелкие пятна классов"                                             # Название функции в сервисе.
MAX_KM2 = 0.01                                                            # Мелкое пятно – меньше 0,01 км² (1 га, около 11 пикселей 30 м).


def extension(maps, card, result):
    """Для каждого класса последнего периода – число пятен меньше MAX_KM2 и доля площади класса в них."""
    period = sorted(maps, key=str)[-1]                                    # Последний период.
    side = result["pixel_km2"] ** 0.5 * 1000                              # Сторона пикселя, м.
    rows = []                                                             # Строка на каждый класс.
    for code, name in enumerate(card["classes"]):                         # Каждый класс.
        mask = (maps[period] == code).astype("uint8")                     # Маска класса.
        polygons = [shape(g) for g, _ in shapes(mask, mask=mask == 1, transform=Affine(side, 0, 0, 0, -side, 0))]  # Связные области класса – полигоны.
        km2 = gpd.GeoSeries(polygons).area / 1e6                          # Площадь каждого пятна, км².
        small = km2[km2 < MAX_KM2]                                        # Мелкие пятна.
        rows.append({"класс": name, "мелких пятен": len(small),           # Строка таблицы.
                     "доля площади класса в них, %": round(100 * small.sum() / max(km2.sum(), 1e-9), 1)})
    table = pd.DataFrame(rows)                                            # Таблица классов.
    worst = table.loc[table["доля площади класса в них, %"].idxmax()]     # Класс с наибольшей долей.
    text = f"Больше всего площади в мелких пятнах у класса «{worst['класс']}»: {worst['доля площади класса в них, %']} %"  # Краткий вывод.
    return {"name": NAME, "table": rows, "text": text.replace(".", ",")}  # Результат функции для сервиса.


sample = extension(*r_inputs)                                             # Образец на данных расчёта.
print(sample["text"])                                                     # Краткий вывод.
pd.DataFrame(sample["table"])        
