import numpy as np
import pandas as pd
from scipy.optimize import minimize, LinearConstraint, Bounds

# NLP4 - Planowanie produkcji
# Metoda kontrolna: SLSQP
# Lokalna metoda optymalizacji nieliniowej z ograniczeniami.

# Dane zadania
demand = np.array([0, 200, 550, 900, 1300, 1000], dtype=float)

n_months = len(demand)

max_production = 1000
max_storage = 800
storage_cost = 35

total_demand = np.sum(demand)

# Macierz A liczy skumulowaną produkcję:
# A @ x = [x1, x1+x2, ..., x1+...+x6]
A = np.tril(np.ones((n_months, n_months)))

# Skumulowany popyt po kolejnych miesiącach.
cumulative_demand = np.cumsum(demand)


def storage_levels(x):
    """
    Oblicza stan magazynu po każdym miesiącu.
    """
    return A @ x - cumulative_demand


def production_cost(x):
    """
    Koszt produkcji: c(x) = 15x + 78sqrt(x) + 12.
    """
    x = np.maximum(x, 0)  # zabezpieczenie przed błędami numerycznymi
    return 15 * x + 78 * np.sqrt(x) + 12


def objective_function(x):
    """
    Funkcja celu: koszt produkcji + koszt magazynowania.
    """
    production_total = np.sum(production_cost(x))

    storage = storage_levels(x)
    storage_total = storage_cost * np.sum(storage[:-1])  # miesiące 1-5

    return production_total + storage_total


# Ograniczenie produkcji: 0 <= x_i <= 1000
bounds = Bounds(
    lb=np.zeros(n_months),
    ub=np.full(n_months, max_production)
)

# Ograniczenie magazynu: 0 <= s_i <= 800
# s = A @ x - cumulative_demand
storage_constraint = LinearConstraint(
    A,
    lb=cumulative_demand,
    ub=cumulative_demand + max_storage
)

# Warunek końcowy: suma produkcji = suma popytu
# Oznacza pusty magazyn po 6 miesiącu.
demand_constraint = LinearConstraint(
    np.ones((1, n_months)),
    lb=[total_demand],
    ub=[total_demand]
)

constraints = [storage_constraint, demand_constraint]


def is_feasible(x, tolerance=1e-6):
    """
    Sprawdza ograniczenia produkcji, magazynu i popytu.
    """
    storage = storage_levels(x)

    production_ok = np.all(x >= -tolerance) and np.all(x <= max_production + tolerance)
    storage_ok = np.all(storage >= -tolerance) and np.all(storage <= max_storage + tolerance)
    demand_ok = abs(np.sum(x) - total_demand) <= tolerance

    return production_ok and storage_ok and demand_ok


def print_solution(x, title="Rozwiązanie"):
    """
    Wypisuje rozwiązanie w tabeli.
    """
    storage = storage_levels(x)

    table = pd.DataFrame({
        "Miesiąc": np.arange(1, n_months + 1),
        "Popyt": demand,
        "Produkcja": np.round(x, 2),
        "Magazyn po miesiącu": np.round(storage, 2)
    })

    print("\n" + title)
    print("=" * len(title))
    print(table.to_string(index=False))
    print(f"\nKoszt całkowity: {objective_function(x):.2f} PLN")
    print(f"Czy rozwiązanie dopuszczalne? {is_feasible(x)}")


# SLSQP wymaga punktu startowego.
# Używamy kilku dopuszczalnych punktów startowych.
starting_points = [
    np.array([100, 100, 750, 1000, 1000, 1000], dtype=float),
    np.array([300, 0, 650, 1000, 1000, 1000], dtype=float),
    np.array([0, 500, 450, 1000, 1000, 1000], dtype=float),
    np.array([200, 0, 750, 1000, 1000, 1000], dtype=float),
]

best_result = None

# Uruchomienie SLSQP dla każdego punktu startowego.
for idx, x0 in enumerate(starting_points, start=1):

    print(f"\n\nSTART {idx}")
    print("-" * 40)
    print("Punkt startowy:", x0)
    print("Magazyn dla punktu startowego:", storage_levels(x0))
    print("Czy punkt startowy dopuszczalny?", is_feasible(x0))
    print(f"Koszt punktu startowego: {objective_function(x0):.2f} PLN")

    result = minimize(
        objective_function,
        x0,
        method="SLSQP",
        bounds=bounds,
        constraints=constraints,
        options={
            "ftol": 1e-10,
            "maxiter": 1000,
            "disp": False
        }
    )

    if result.success:
        x_opt = result.x
        cost_opt = objective_function(x_opt)

        print("\nOptymalizacja zakończona sukcesem.")
        print("Znalezione rozwiązanie:", np.round(x_opt, 4))
        print("Magazyn:", np.round(storage_levels(x_opt), 4))
        print(f"Koszt końcowy: {cost_opt:.2f} PLN")

        # Zapamiętanie najlepszego wyniku.
        if best_result is None or cost_opt < objective_function(best_result.x):
            best_result = result

    else:
        print("\nOptymalizacja nie powiodła się.")
        print("Komunikat:", result.message)

# Wynik końcowy.
if best_result is not None:
    print_solution(best_result.x, title="Najlepsze znalezione rozwiązanie")
else:
    print("\nNie udało się znaleźć żadnego poprawnego rozwiązania.")
