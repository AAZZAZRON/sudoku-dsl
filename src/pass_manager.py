from src.ast import AST

from .compiler_pass import *
from tests.fuzz.properties.property import (
    Property,
    EliminateSettingsProperty,
    ExpandExpandableAreasProperty,
    EliminateAreaSugarProperty,
    AreaFlatteningProperty,
    EliminateDupedAreaProperty,
    EliminateEmptyStmtsProperty,
)

class PassManager:
    def __init__(self):
        self.passes = [
            # Propagate settings into RequestCtx, and eliminate settings statements from AST
            EliminateSettingsPass(),
            EliminateSettingsProperty(),

            # Expand all expandable areas (Rows, Cols, Boxes, etc.) into corresponding Row/Column/Box objects
            ExpandExpandableAreasPass(),
            ExpandExpandableAreasProperty(),

            # Expands all Rows, Cols, Boxes, etc. into corresponding Region/Cells objects
            EliminateAreaSugarPass(),
            EliminateAreaSugarProperty(),

            # Flatten Region and Cells objects into a single list of areas
            AreaFlatteningPass(),
            AreaFlatteningProperty(),

            # Eliminates duplicate Cell objects in Region/Cells objects
            EliminateDupedAreaPass(),
            EliminateDupedAreaProperty(),

            # Removes UniquenessStmts whose area is empty
            EliminateEmptyStmtsPass(),
            EliminateEmptyStmtsProperty(),

            # Ensures the area in Region objects is one connected component
            CheckRegionConnectivenessPass(),
        ]
        self.rctx = RequestCtx()

    def run(self, ast: AST, debug: bool = False) -> AST:
        for p in self.passes:
            if isinstance(p, Property) and not debug:
                continue
            ast = p.run(ast, self.rctx)
        return ast
