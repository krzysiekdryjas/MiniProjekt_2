import numpy as np
from scipy.optimize import differential_evolution

# NLP4 - Planowanie produkcji
# Metoda kontrolna: Differential Evolution
# Metoda globalna, która nie wymaga punktu startowego.

# Dane zadania
DEMAND = np.array([0, 200, 550, 900, 1300, 1000], dtype=float)

MONTHS = 6
MAX_PRODUCTION = 1000.0
MAX_STORAGE = 800.0
STORAGE_COST = 35.0


def production_cost(x):
    """
    Koszt produkcji: c(x) = 15x + 78sqrt(x) + 12.
    """
    x = np.maximum(x, 0)  # zabezpieczenie przed błędami numerycznymi
    return 15 * x + 78 * np.sqrt(x) + 12


def reconstruct_plan(inventory_1_to_5):
    """
    Odtwarza produkcję i magazyn na podstawie m1,...,m5.
    """

    # Zmiennymi decyzyjnymi są magazyny po miesiącach 1-5.
    # Magazyn po miesiącu 6 ustawiamy na 0.
    inventory = np.append(inventory_1_to_5, 0.0)

    # Magazyn z poprzedniego miesiąca, gdzie m0 = 0.
    previous_inventory = np.insert(inventory_1_to_5, 0, 0.0)

    # Bilans: produkcja = popyt + magazyn obecny - magazyn poprzedni
    production = DEMAND + inventory - previous_inventory

    return production, inventory


def is_feasible(production, inventory, tol=1e-5):
    """
    Sprawdza ograniczenia produkcji i magazynu.
    """

    production_ok = np.all(production >= -tol) and np.all(production <= MAX_PRODUCTION + tol)
    inventory_ok = np.all(inventory >= -tol) and np.all(inventory <= MAX_STORAGE + tol)

    return production_ok and inventory_ok


def objective(inventory_1_to_5):
    """
    Funkcja celu dla Differential Evolution.
    """

    # Z magazynów odtwarzamy pełny plan produkcji.
    production, inventory = reconstruct_plan(inventory_1_to_5)

    # Rozwiązania niedopuszczalne dostają dużą karę.
    if not is_feasible(production, inventory):
        return 10 ** 12

    # Koszt produkcji i magazynowania.
    total_production_cost = np.sum(production_cost(production))
    total_storage_cost = STORAGE_COST * np.sum(inventory[:-1])

    return total_production_cost + total_storage_cost


def clean(values, tol=1e-5):
    """
    Zeruje bardzo małe wartości numeryczne.
    """
    values = values.copy()
    values[np.abs(values) < tol] = 0.0
    return values


# Zakresy zmiennych: m1,...,m5 od 0 do 800.
bounds = [(0, MAX_STORAGE) for _ in range(MONTHS - 1)]

# Uruchomienie metody Differential Evolution.
result = differential_evolution(
    objective,
    bounds=bounds,
    seed=42,
    maxiter=500,
    popsize=15,
    tol=1e-7,
    polish=True
)

# Odtworzenie planu produkcji z najlepszego rozwiązania.
production, inventory = reconstruct_plan(result.x)

production = clean(production)
inventory = clean(inventory)

# Obliczenie kosztów dla otrzymanego rozwiązania.
production_costs = production_cost(production)
storage_costs = STORAGE_COST * inventory[:-1]

total_production_cost = np.sum(production_costs)
total_storage_cost = np.sum(storage_costs)
total_cost = total_production_cost + total_storage_cost

# Prezentacja wyników.
print("\nMETODA: DIFFERENTIAL EVOLUTION")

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
