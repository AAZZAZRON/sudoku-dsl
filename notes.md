## 07/18
- design basic language (cells, unique constraint, other misc. settings like Name and GridStmt)
- implemented lexer and parser

## 07/19
- added area flattening pass and set up testing framework

## 07/21
- think more about testing framework and set up unit tests for area flattening pass
- add eliminate deduped area pass

## 07/23
- found repetitive graph traversal pattern
- extracted out into a visitor - this makes passes much easier to write
- thought about extending the language further
    - DSL compiler -> constraint graph (which should have enough information for styling and constraint logic)
    - build a separate frontend, where on edit, check the constraints on that cell to assert the graph is correct
- need to eventually add golden tests. Not sure what the best way is to easily write test cases for this :(. Maybe a combinatorial generator :O
- added eliminate area sugar pass (not done)
    - maybe there should be a good way to assert pre/post conditions
- fully thought out `Area` architecture
    - Rows, Columns, Row, Column, Boxes, Box, Cells, Cell, Region, Diagonal

## 07/25
- To add a new type to the compiler
- add the corresponding tokens to `tokens.py` and how to lex them in `lexer.py`. Create corresponding types in `src/ast` and how to parse them in `parser.py`. Add default methods to `src.visitors`.
- #todo create combinatorial test case generator with expectation golden files. 

## 07/26
- #TODO: fix diagonals
- added Cells and better Box extrapolation
- fixed bug so that unique Rows actually expands to unique Row 1, unique Row 2, etc. 
- added region connectivity checker to differentiate between Region and Cells
- #Todo: better stack trace error handling? (line numbers)
- #TODO: need to get a basic frontend working so I can test the whole thing end to end in the beginning to catch anything that happens