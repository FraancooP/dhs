from antlr4 import Token
from compiladorVisitor import compiladorVisitor
from compiladorParser import compiladorParser


class Caminante(compiladorVisitor):

    def __init__(self):
        super().__init__()
        self.instr = 0
        self.hojas = 0

    def visitPrograma(self, ctx: compiladorParser.ProgramaContext):
        print("Programa procesado por el Caminante")
        return self.visitChildren(ctx)

    def visitInstruccion(self, ctx: compiladorParser.InstruccionContext):
        self.instr += 1
        return self.visitChildren(ctx)

    def visitDeclaracion(self, ctx: compiladorParser.DeclaracionContext):
        print("Declaracion: " + ctx.getText())
        return self.visitChildren(ctx)

    def visitAsignacion(self, ctx: compiladorParser.AsignacionContext):
        print("Asignacion: " + ctx.getText())
        return self.visitChildren(ctx)

    def visitTerminal(self, node):
        if node.getSymbol().type != Token.EOF:
            self.hojas += 1

        return super().visitTerminal(node)

    def printNumeroHojas(self):
        print("Cantidad de hojas:", self.hojas)
        print("Cantidad de instrucciones:", self.instr)