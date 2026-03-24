from dataclasses import dataclass


@dataclass(frozen=True)
class RobotModel:
    name: str
    description: str
    score_large_area: int
    score_pets: int
    score_mopping: int
    score_budget_mid: int
    score_budget_high: int


ROBOTS: list[RobotModel] = [
    RobotModel(
        name="Roomba Combo j5+",
        description="Пылесос + влажная уборка, карта помещений, автосбор мусора в док-станцию.",
        score_large_area=2,
        score_pets=3,
        score_mopping=3,
        score_budget_mid=2,
        score_budget_high=2,
    ),
    RobotModel(
        name="Roomba j7+",
        description="Мощный пылесос для домов с животными, обход препятствий, автосбор мусора.",
        score_large_area=2,
        score_pets=4,
        score_mopping=0,
        score_budget_mid=1,
        score_budget_high=3,
    ),
    RobotModel(
        name="Roomba Combo i5",
        description="Универсальный вариант для квартир: сухая и лёгкая влажная уборка.",
        score_large_area=1,
        score_pets=2,
        score_mopping=2,
        score_budget_mid=3,
        score_budget_high=1,
    ),
    RobotModel(
        name="Roomba 694",
        description="Доступная модель для небольших и средних квартир.",
        score_large_area=0,
        score_pets=1,
        score_mopping=0,
        score_budget_mid=2,
        score_budget_high=0,
    ),
]
