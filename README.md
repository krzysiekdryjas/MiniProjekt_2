# MiniProjekt 2 — Zadanie NLP4

## Programowanie nieliniowe w Pythonie

### Autorzy

* Krzysztof Dryjas
* Kacper Karkosz

---

# Opis projektu

Projekt przedstawia rozwiązanie problemu planowania produkcji pewnego artykułu na okres 6 miesięcy.

Celem programu jest wyznaczenie takiego planu produkcji, aby:

* spełnić popyt w każdym miesiącu,
* nie przekroczyć maksymalnej produkcji miesięcznej,
* nie przekroczyć pojemności magazynu,
* zminimalizować całkowity koszt produkcji i magazynowania.

Problem jest zadaniem programowania nieliniowego, ponieważ koszt produkcji zawiera składnik pierwiastkowy.

---

# Wykorzystane technologie

* Python 3
* NumPy
* SciPy

---

# Zastosowane metody

Problem został rozwiązany dwiema metodami komputerowymi:

1. **Programowy przegląd wierzchołków obszaru dopuszczalnego**

   Jest to metoda podstawowa. Program generuje możliwe wierzchołki obszaru dopuszczalnego, sprawdza ograniczenia i wybiera punkt o najmniejszym koszcie.

2. **Differential Evolution z biblioteki SciPy**

   Jest to metoda dodatkowa, użyta do kontroli wyniku. Algorytm `differential_evolution` jest metodą globalną, która nie wymaga ręcznego podawania punktu startowego.

Obie metody zwracają ten sam plan produkcji. Różnica w koszcie na poziomie około 0.01 PLN wynika z przybliżeń numerycznych metody SciPy.

---

# Instalacja

```bash
pip install numpy scipy
```

---

# Uruchomienie programu

Metoda przeglądu wierzchołków:

```bash
python main.py
```

Metoda Differential Evolution:

```bash
python scipy_version.py
```

---

# Dane zadania

Popyt w kolejnych miesiącach:

```text
miesiąc:  1    2    3    4     5     6
popyt:   0   200  550  900  1300  1000
```

Koszt produkcji `x` ton w jednym miesiącu:

```text
c(x) = 15x + 78√x + 12
```

Koszt magazynowania:

```text
35 PLN za 1 tonę przez miesiąc
```

Ograniczenia:

```text
0 <= produkcja w miesiącu <= 1000
0 <= stan magazynu <= 800
popyt w każdym miesiącu musi być spełniony
```

---

# Model matematyczny

Zmienna decyzyjna:

```text
x_i - produkcja w miesiącu i
```

Stan magazynu po miesiącu `i`:

```text
s_i = suma produkcji od miesiąca 1 do i - suma popytu od miesiąca 1 do i
```

Funkcja celu:

```text
min F(x) = suma kosztów produkcji + suma kosztów magazynowania
```

czyli:

```text
min F(x) =
Σ(15x_i + 78√x_i + 12) + 35Σs_i
```

Ograniczenia:

```text
0 <= x_i <= 1000
0 <= s_i <= 800
s_i >= 0
suma produkcji = suma popytu
```

Warunek `suma produkcji = suma popytu` oznacza, że po zakończeniu 6. miesiąca nie zostawiamy nadmiaru produktu w magazynie. Nadmiarowy zapas nie dawałby żadnej korzyści, a zwiększałby koszt.

---

# Wynik programu

Optymalny plan produkcji:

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

Wynik metody Differential Evolution:

```text
87460.94 PLN
```

Różnica wynika z numerycznego charakteru metody SciPy.

---

# Interpretacja wyniku

W miesiącu 5 popyt wynosi 1300 ton, natomiast maksymalna produkcja miesięczna to 1000 ton.

Oznacza to, że część produktu trzeba wyprodukować wcześniej i przechować w magazynie.

Optymalny plan zakłada:

* produkcję 750 ton w miesiącu 3,
* produkcję 1000 ton w miesiącu 4,
* zgromadzenie 300 ton zapasu przed miesiącem 5,
* wykorzystanie zapasu w miesiącu 5.

Dzięki temu popyt jest spełniony, a koszt magazynowania pozostaje możliwie niski.

---

# Porównanie metod

```text
Metoda                         Koszt [PLN]     Wynik
---------------------------------------------------------------
Przegląd wierzchołków          87460.93        wynik główny
Differential Evolution         87460.94        wynik kontrolny
```

Obie metody wskazały ten sam plan produkcji:

```text
[0, 200, 750, 1000, 1000, 1000]
```

---

# Wnioski

Program poprawnie wyznaczył optymalny plan produkcji spełniający wszystkie ograniczenia.

Najważniejszy element rozwiązania to wcześniejsze wyprodukowanie zapasu przed miesiącem 5, ponieważ w tym miesiącu popyt przekracza maksymalną możliwą produkcję.

Metoda przeglądu wierzchołków została przyjęta jako metoda główna, ponieważ daje wynik deterministyczny. Metoda Differential Evolution została użyta jako dodatkowe potwierdzenie poprawności wyniku.

---

# Struktura projektu

```text
MiniProjekt_2/
│
├── main.py
├── scipy_version.py
├── README.md
└── .gitignore
```

---

# Bibliografia

* https://numpy.org/doc/
* https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.differential_evolution.html
* https://docs.scipy.org/doc/scipy/reference/optimize.html
