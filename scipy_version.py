import numpy as np
from scipy.optimize import differential_evolution

# NLP4 - Planowanie produkcji
# Metoda 2: Differential Evolution z biblioteki SciPy

# Zmiennymi decyzyjnymi są stany magazynu po miesiącach 1-5:
#   m1, m2, m3, m4, m5

# Magazyn po miesiącu 6 przyjmujemy jako 0, ponieważ po zakończeniu
# planowania nie ma sensu zostawiać produktu w magazynie.

# Produkcję odtwarzamy z równania bilansu:
#   produkcja_i = popyt_i + magazyn_i - magazyn_{i-1}
# gdzie magazyn_0 = 0.

# Differential Evolution jest metodą globalną, która nie wymaga
# ręcznego punktu startowego. W tym projekcie traktujemy ją jako
# metodę kontrolną dla metody przeglądu wierzchołków.

# Dane zadania

DEMAND = np.array([0, 200, 550, 900, 1300, 1000], dtype=float)

MONTHS = 6
MAX_PRODUCTION = 1000.0
MAX_STORAGE = 800.0
STORAGE_COST = 35.0


# Funkcje pomocnicze

def production_cost(x):
    """
    Koszt produkcji x ton:
        c(x) = 15x + 78*sqrt(x) + 12

    np.maximum(x, 0) zabezpiecza przed bardzo małymi błędami numerycznymi,
    np. gdy solver poda x = -0.000000001.
    """
    x = np.maximum(x, 0)
    return 15 * x + 78 * np.sqrt(x) + 12


def reconstruct_plan(inventory_1_to_5):
    """
    Na podstawie magazynów m1,...,m5 odtwarza:
        - produkcję w miesiącach 1-6,
        - magazyn po miesiącach 1-6.

    Parametr:
        inventory_1_to_5 = [m1, m2, m3, m4, m5]
    """

    # Magazyn po miesiącach 1-6.
    # Ostatni magazyn ustawiamy na 0.
    inventory = np.append(inventory_1_to_5, 0.0)

    # Magazyn z poprzedniego miesiąca:
    # [m0, m1, m2, m3, m4, m5], gdzie m0 = 0.
    previous_inventory = np.insert(inventory_1_to_5, 0, 0.0)

    # Bilans:
    # inventory_i = previous_inventory_i + production_i - demand_i
    # więc:
    # production_i = demand_i + inventory_i - previous_inventory_i
    production = DEMAND + inventory - previous_inventory

    return production, inventory


def is_feasible(production, inventory, tol=1e-5):
    """
    Sprawdza ograniczenia:
        0 <= production_i <= 1000
        0 <= inventory_i <= 800
    """

    production_ok = np.all(production >= -tol) and np.all(production <= MAX_PRODUCTION + tol)
    inventory_ok = np.all(inventory >= -tol) and np.all(inventory <= MAX_STORAGE + tol)

    return production_ok and inventory_ok


def objective(inventory_1_to_5):
    """
    Funkcja celu dla algorytmu Differential Evolution.

    Algorytm wybiera magazyny m1,...,m5.
    Na tej podstawie odtwarzamy produkcję.

    Jeżeli rozwiązanie łamie ograniczenia, zwracamy dużą karę.
    Dzięki temu algorytm unika rozwiązań niedopuszczalnych.
    """

    production, inventory = reconstruct_plan(inventory_1_to_5)

    if not is_feasible(production, inventory):
        return 10 ** 12

    total_production_cost = np.sum(production_cost(production))
    total_storage_cost = STORAGE_COST * np.sum(inventory)

    return total_production_cost + total_storage_cost


def clean(values, tol=1e-5):
    """
    Zamienia bardzo małe wartości numeryczne na 0.
    """
    values = values.copy()
    values[np.abs(values) < tol] = 0.0
    return values


# Uruchomienie optymalizacji

# Szukamy wartości m1,...,m5 w zakresie od 0 do 800.
bounds = [(0, MAX_STORAGE) for _ in range(MONTHS - 1)]

result = differential_evolution(
    objective,
    bounds=bounds,
    seed=42,
    maxiter=500,
    popsize=15,
    tol=1e-7,
    polish=True
)

# Wyniki

production, inventory = reconstruct_plan(result.x)

production = clean(production)
inventory = clean(inventory)

production_costs = production_cost(production)
storage_costs = STORAGE_COST * inventory

total_production_cost = np.sum(production_costs)
total_storage_cost = np.sum(storage_costs)
total_cost = total_production_cost + total_storage_cost

print("\nMETODA 2: DIFFERENTIAL EVOLUTION")

print("\nStatus solvera:")
print(result.message)

print(f"\nCzy rozwiązanie dopuszczalne: {is_feasible(production, inventory)}")
print(f"Całkowity koszt: {total_cost:.2f} PLN")

print("\nTabela podsumowująca:")
print("Miesiąc | Popyt [t] | Produkcja [t] | Magazyn po miesiącu [t]")
print("-------------------------------------------------------------")

for i in range(MONTHS):
    print(
        f"{i + 1:^7} | "
        f"{DEMAND[i]:^9.0f} | "
        f"{production[i]:^13.2f} | "
        f"{inventory[i]:^23.2f}"
    )

print("\nPodsumowanie kosztów:")
print(f"Suma kosztów produkcji:      {total_production_cost:.2f} PLN")
print(f"Suma kosztów magazynowania:  {total_storage_cost:.2f} PLN")
print(f"Całkowity koszt:             {total_cost:.2f} PLN")

print("\nKontrola ograniczeń:")
print(f"Minimalna produkcja: {np.min(production):.2f} ton")
print(f"Maksymalna produkcja: {np.max(production):.2f} ton")
print(f"Minimalny magazyn:   {np.min(inventory):.2f} ton")
print(f"Maksymalny magazyn:  {np.max(inventory):.2f} ton")
