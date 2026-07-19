# Sudokode — a Sudoku Board Generation DSL

---

## Program
A program is one or more **statements**.

---

## Statement
A statement is one of:

| Form                    | Description                        |
|-------------------------|------------------------------------|
| `name <id>`             | Names the puzzle                   |
| `grid # by #`           | Defines the grid dimensions        |
| `numbers { #, #, ... }` | Specifies a set of numbers         |
| `unique area`           | Declares a uniqueness rule         |

---

## Area
An area refers to a region of the grid. It can be:

- `r#c#` — a single cell (e.g. row 2, column 3)
- `row #` or `column #` — a single row or column
- `rows` or `columns` — all rows or all columns
- `box #` or `boxes # by #` — a box or set of boxes
- `region { ... }` — a named custom region made up of one or more areas. Areas can nest. 
