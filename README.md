# MiniProjekt 2 — Zadanie NLP4

## Programowanie nieliniowe w Pythonie

### Autorzy

* Krzysztof Dryjas
* Kacper Karkosz

---

## Opis projektu

Projekt dotyczy planowania produkcji pewnego artykułu na okres 6 miesięcy.

Celem jest wyznaczenie takiego planu produkcji, aby:

* spełnić popyt w każdym miesiącu,
* nie przekroczyć maksymalnej produkcji miesięcznej,
* nie przekroczyć pojemności magazynu,
* zminimalizować całkowity koszt produkcji i magazynowania.

Problem jest zadaniem programowania nieliniowego, ponieważ funkcja kosztu produkcji zawiera składnik pierwiastkowy.

---

## Dane zadania

Popyt w kolejnych miesiącach:

```text
miesiąc:  1    2    3    4     5     6
popyt:   0   200  550  900  1300  1000
```

Koszt produkcji `x` ton:

```text
c(x) = 15x + 78√x + 12
```

Ograniczenia:

```text
0 <= produkcja w miesiącu <= 1000
0 <= stan magazynu <= 800
koszt magazynowania = 35 PLN / tonę / miesiąc
```

---

## Model matematyczny

Zmienna decyzyjna:

```text
x_i — produkcja w miesiącu i
```

Stan magazynu:

```text
s_i = suma produkcji do miesiąca i - suma popytu do miesiąca i
```

Funkcja celu:

```text
min F(x) = suma kosztów produkcji + suma kosztów magazynowania
```

czyli:

```text
F(x) = Σ(15x_i + 78√x_i + 12) + 35Σs_i
```

Koszt magazynowania liczony jest dla miesięcy 1–5. Po 6. miesiącu zakładamy pusty magazyn, czyli:

```text
suma produkcji = suma popytu
```

---

## Zastosowane metody

W projekcie zastosowano trzy główne metody numeryczne:

### 1. GEKKO

Główna metoda rozwiązania problemu.

Model zapisano bezpośrednio jako zadanie programowania nieliniowego:

* zmienne: produkcja i magazyn,
* ograniczenia: bilans magazynu, limity produkcji i magazynu,
* funkcja celu: koszt produkcji i magazynowania.

Solver GEKKO rozwiązuje problem numerycznie, bez stosowania przeglądu zupełnego.

Plik:

```bash
python gekko_version.py
```

---

### 2. SLSQP

Metoda kontrolna z biblioteki SciPy.

SLSQP jest lokalną metodą optymalizacji nieliniowej z ograniczeniami. Ponieważ wymaga punktu startowego, została uruchomiona dla kilku różnych dopuszczalnych punktów początkowych.

Plik:

```bash
python slsqp_version.py
```

---

### 3. Differential Evolution

Druga metoda kontrolna z biblioteki SciPy.

Differential Evolution jest metodą globalną/populacyjną. Nie wymaga punktu startowego, tylko zakresów zmiennych. W tej wersji zmiennymi są stany magazynu po miesiącach 1–5, a produkcja jest odtwarzana z bilansu.

Plik:

```bash
python differential_evolution_version.py
```

---

## Plik dodatkowy

Dodatkowo w projekcie znajduje się plik:

```bash
python feasible_solution.py
```

Jest to pomocnicza weryfikacja rozwiązania dopuszczalnego. Nie jest to główna metoda rozwiązania problemu, tylko dodatkowy plik sprawdzający poprawność wyniku i ograniczeń.

---

## Wynik końcowy

Wszystkie trzy główne metody wskazały ten sam plan produkcji:

```text
produkcja = [0, 200, 750, 1000, 1000, 1000]
magazyn   = [0, 0, 200, 300, 0, 0]
```

Tabela wyniku:

```text
Miesiąc | Popyt | Produkcja | Magazyn po miesiącu
---------------------------------------------------
   1    |   0   |     0     |          0
   2    |  200  |    200    |          0
   3    |  550  |    750    |        200
   4    |  900  |   1000    |        300
   5    | 1300  |   1000    |          0
   6    | 1000  |   1000    |          0
```

Minimalny koszt całkowity:

```text
87460.93 PLN
```

Niewielkie różnice między metodami mogą wynikać z przybliżeń numerycznych.

---

## Porównanie metod

```text
Metoda                   Koszt [PLN]      Rola
------------------------------------------------------------
GEKKO                    87460.93         metoda główna
SLSQP                    87460.93         metoda kontrolna
Differential Evolution   ok. 87460.93     metoda kontrolna
```

---

## Instalacja

```bash
pip install numpy scipy pandas gekko
```

---

## Struktura projektu

```text
MiniProjekt_2/
│
├── gekko_version.py
├── slsqp_version.py
├── differential_evolution_version.py
├── feasible_solution.py
├── README.md
└── .gitignore
```

---

## Wnioski

Problem został rozwiązany metodami numerycznymi, bez stosowania przeglądu zupełnego jako głównej metody.

Główne rozwiązanie uzyskano za pomocą GEKKO, a wynik potwierdzono metodami SLSQP oraz Differential Evolution.

Otrzymany plan spełnia wszystkie ograniczenia i minimalizuje całkowity koszt produkcji oraz magazynowania.