import numpy as np
import itertools

# NLP4 - Planowanie produkcji
# Plik dodatkowy: weryfikacja przez kandydatów z aktywnych ograniczeń.
# Nie jest to główna metoda rozwiązania problemu.

# Dane zadania
DEMAND = np.array([0, 200, 550, 900, 1300, 1000], dtype=float)

N = len(DEMAND)
MAX_PRODUCTION = 1000.0
MAX_STORAGE = 800.0
STORAGE_COST = 35.0
TOTAL_DEMAND = np.sum(DEMAND)


def production_cost(x):
    """
    Koszt produkcji: c(x) = 15x + 78sqrt(x) + 12.
    """
    x = np.maximum(x, 0)
    return 15 * x + 78 * np.sqrt(x) + 12


def inventory(x):
    """
    Oblicza stan magazynu po każdym miesiącu.
    """
    return np.cumsum(x - DEMAND)


def total_cost(x):
    """
    Funkcja celu: koszt produkcji + koszt magazynowania.
    """
    inv = inventory(x)

    cost_prod = np.sum(production_cost(x))
    cost_storage = STORAGE_COST * np.sum(inv[:-1])  # miesiące 1-5

    return cost_prod + cost_storage


def is_feasible(x, tol=1e-7):
    """
    Sprawdza ograniczenia produkcji, magazynu i popytu.
    """
    inv = inventory(x)

    return (
            np.all(x >= -tol) and
            np.all(x <= MAX_PRODUCTION + tol) and
            np.all(inv >= -tol) and
            np.all(inv <= MAX_STORAGE + tol) and
            abs(np.sum(x) - TOTAL_DEMAND) <= tol
    )


def clean(x, tol=1e-8):
    """
    Zeruje małe błędy numeryczne.
    """
    x = x.copy()
    x[np.abs(x) < tol] = 0.0
    return x


# Lista możliwych ograniczeń aktywnych.
constraints = []

# Ograniczenia produkcji: x_i = 0 lub x_i = 1000.
for i in range(N):
    a = np.zeros(N)
    a[i] = 1.0

    constraints.append((f"x{i + 1} = 0", a.copy(), 0.0))
    constraints.append((f"x{i + 1} = 1000", a.copy(), MAX_PRODUCTION))

# Ograniczenia magazynu dla miesięcy 1-5:
# s_i = 0 lub s_i = 800.
# s6 wynika z warunku sumy produkcji.
for i in range(N - 1):
    a = np.zeros(N)
    a[:i + 1] = 1.0

    demand_sum = np.sum(DEMAND[:i + 1])

    constraints.append((f"s{i + 1} = 0", a.copy(), demand_sum))
    constraints.append((f"s{i + 1} = 800", a.copy(), demand_sum + MAX_STORAGE))

best_x = None
best_cost = float("inf")
best_active = None
feasible_count = 0

# Warunek końcowy: suma produkcji = suma popytu.
base_row = np.ones(N)
base_value = TOTAL_DEMAND

# Dobieramy 5 ograniczeń aktywnych do warunku końcowego.
for selected in itertools.combinations(constraints, N - 1):

    A_rows = [base_row]
    b_values = [base_value]
    active_names = []

    for name, row, value in selected:
        A_rows.append(row)
        b_values.append(value)
        active_names.append(name)

    A = np.vstack(A_rows)
    b = np.array(b_values)

    # Pomijamy układy, które nie wyznaczają jednoznacznego punktu.
    if np.linalg.matrix_rank(A) < N:
        continue

    x_candidate = np.linalg.solve(A, b)
    x_candidate = clean(x_candidate)

    # Sprawdzamy tylko kandydatów spełniających ograniczenia.
    if is_feasible(x_candidate):
        feasible_count += 1
        cost = total_cost(x_candidate)

        # Zapamiętujemy najlepszego dopuszczalnego kandydata.
        if cost < best_cost:
            best_cost = cost
            best_x = x_candidate
            best_active = active_names

if best_x is None:
    raise RuntimeError("Nie znaleziono dopuszczalnego rozwiązania.")

# Obliczenie wyników dla najlepszego kandydata.
best_inventory = inventory(best_x)
production_costs = production_cost(best_x)
storage_costs = STORAGE_COST * best_inventory[:-1]

# Prezentacja wyników.
print("\nPLIK DODATKOWY: WERYFIKACJA ROZWIĄZANIA")

print(f"\nLiczba dopuszczalnych kandydatów: {feasible_count}")
print(f"Minimalny koszt: {best_cost:.2f} PLN")

print("\nTabela podsumowująca:")
print("Miesiąc | Popyt [t] | Produkcja [t] | Magazyn po miesiącu [t]")
print("-------------------------------------------------------------")

for i in range(N):
    print(
        f"{i + 1:^7} | "
        f"{DEMAND[i]:^9.0f} | "
        f"{best_x[i]:^13.2f} | "
        f"{best_inventory[i]:^23.2f}"
    )

print("\nPodsumowanie kosztów:")
print(f"Suma kosztów produkcji:      {np.sum(production_costs):.2f} PLN")
print(f"Suma kosztów magazynowania:  {np.sum(storage_costs):.2f} PLN")
print(f"Całkowity koszt:             {best_cost:.2f} PLN")

print("\nAktywne ograniczenia w najlepszym kandydacie:")
for name in best_active:
    print(f"- {name}")

print("\nKontrola ograniczeń:")
print(f"Minimalna produkcja: {np.min(best_x):.2f} ton")
print(f"Maksymalna produkcja: {np.max(best_x):.2f} ton")
print(f"Minimalny magazyn:   {np.min(best_inventory):.2f} ton")
print(f"Maksymalny magazyn:  {np.max(best_inventory):.2f} ton")
print(f"Suma produkcji:      {np.sum(best_x):.2f} ton")
print(f"Suma popytu:         {TOTAL_DEMAND:.2f} ton")
print(f"Czy dopuszczalne:    {is_feasible(best_x)}")
