from gekko import GEKKO
import numpy as np

# NLP4 - Planowanie produkcji
# Metoda główna: GEKKO
# Model zapisany jako zadanie NLP z ograniczeniami.

# Dane zadania
demand = [0, 200, 550, 900, 1300, 1000]

n_months = len(demand)

max_production = 1000
max_storage = 800
storage_cost = 35

# Utworzenie modelu GEKKO
m = GEKKO(remote=False)

# Zmienne decyzyjne:
# x[i] - produkcja w miesiącu i
x = [
    m.Var(lb=0, ub=max_production, name=f"x_{i + 1}")
    for i in range(n_months)
]

# s[i] - stan magazynu po miesiącu i
s = [
    m.Var(lb=0, ub=max_storage, name=f"s_{i + 1}")
    for i in range(n_months)
]

# Bilans magazynu:
# magazyn po miesiącu = magazyn poprzedni + produkcja - popyt

# Dla pierwszego miesiąca magazyn początkowy wynosi 0
m.Equation(s[0] == x[0] - demand[0])

# Bilans dla kolejnych miesięcy
for i in range(1, n_months):
    m.Equation(s[i] == s[i - 1] + x[i] - demand[i])

# Po ostatnim miesiącu magazyn ma być pusty
m.Equation(s[-1] == 0)

# Koszt produkcji w każdym miesiącu
production_cost = [
    15 * x[i] + 78 * m.sqrt(x[i]) + 12
    for i in range(n_months)
]

# Koszt magazynowania liczymy po miesiącach 1-5
storage_cost_total = storage_cost * sum(s[:-1])

# Funkcja celu: koszt produkcji + koszt magazynowania
total_cost = sum(production_cost) + storage_cost_total

m.Minimize(total_cost)

# Solver APOPT
m.options.SOLVER = 1

# Rozwiązanie modelu
m.solve(disp=True)

# Pobranie wyników z modelu
production = np.array([var.value[0] for var in x])
inventory = np.array([var.value[0] for var in s])

# Obliczenie kosztów dla otrzymanego rozwiązania
prod_cost_values = 15 * production + 78 * np.sqrt(production) + 12
storage_cost_values = storage_cost * inventory[:-1]

total_production_cost = np.sum(prod_cost_values)
total_storage_cost = np.sum(storage_cost_values)
total_cost_value = total_production_cost + total_storage_cost

# Prezentacja wyników
print("\nMETODA: GEKKO")

print("\nTabela podsumowująca:")
print("Miesiąc | Popyt [t] | Produkcja [t] | Magazyn po miesiącu [t]")
print("-------------------------------------------------------------")

for i in range(n_months):
    print(
        f"{i + 1:^7} | "
        f"{demand[i]:^9.0f} | "
        f"{production[i]:^13.2f} | "
        f"{inventory[i]:^23.2f}"
    )

print("\nPodsumowanie kosztów:")
print(f"Suma kosztów produkcji:      {total_production_cost:.2f} PLN")
print(f"Suma kosztów magazynowania:  {total_storage_cost:.2f} PLN")
print(f"Całkowity koszt:             {total_cost_value:.2f} PLN")

print("\nKontrola ograniczeń:")
print(f"Minimalna produkcja: {np.min(production):.2f} ton")
print(f"Maksymalna produkcja: {np.max(production):.2f} ton")
print(f"Minimalny magazyn:   {np.min(inventory):.2f} ton")
print(f"Maksymalny magazyn:  {np.max(inventory):.2f} ton")
print(f"Magazyn końcowy:     {inventory[-1]:.2f} ton")
