# Runs after EliminateDupedAreaPass to ensure that all regions are connected. 
from src.compiler_pass.compiler_pass import CompilerPass, RequestCtx
from src.compiler_pass.exceptions import CompilerPassException
from src.ast import *
from src.visitors.ast_visitor import ASTVisitor
from collections import deque

class CheckRegionConnectivenessPass(CompilerPass, ASTVisitor):
    def isConnected(self, area: list[Cell]) -> bool:
        s = set(area)
        start = deque([area[0]])
        visited = set()
        moves = [[1, 0], [0, 1], [-1, 0], [0, -1]]
        while start:
            cell = start.popleft()
            visited.add(cell)
            for move in moves:
                new_cell = Cell(cell.row + move[0], cell.col + move[1])
                if new_cell in s and new_cell not in visited:
                    start.append(new_cell)
        return len(visited) == len(s)

    def handleRegion(self, region: Region):
        if not self.isConnected(region.area):
            raise CompilerPassException(type(self).__name__, "Region object should be connected")
        return region

    def run(self, ast: AST, ctx: RequestCtx) -> AST:
        self.ctx = ctx
        return self.traverseAst(ast)
