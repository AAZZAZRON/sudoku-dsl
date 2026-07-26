from src.ast import AST

from .compiler_pass import *

class PassManager:
    def __init__(self):
        self.passes = [
            # Propagate settings into RequestCtx, and eliminate settings statements from AST
            EliminateSettingsPass(),
            
            # Expand all expandable areas (Rows, Cols, Boxes, etc.) into corresponding Row/Column/Box objects
            ExpandExpandableAreasPass(),
            
            # Expands all Rows, Cols, Boxes, etc. into corresponding Region/Cells objects
            EliminateAreaSugarPass(),
            
            # Flatten Region and Cells objects into a single list of areas
            AreaFlatteningPass(),
            
            # Eliminates duplicate Cell objects in Region/Cells objects
            EliminateDupedAreaPass(),
            
            # Ensures the area in Region objects is one connected component
            CheckRegionConnectivenessPass(),
        ]
        self.rctx = RequestCtx()
    
    def run(self, ast: AST) -> AST:
        for p in self.passes:
            ast = p.run(ast, self.rctx)
        return ast
