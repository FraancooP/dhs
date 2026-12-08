from antlr4 import ErrorNode
from compiladorParser import compiladorParser
from compiladorListener import compiladorListener
from tabla_simbolos import TS


class Escucha(compiladorListener):
    indent = 1
    declaracion = 0
    numNodos = 0

    def __init__(self):
        super().__init__()
        self.ts = TS.getTablaSimbolo()

    def enterPrograma(self, ctx: compiladorParser.ProgramaContext):
        print("Comienza el parsing")

    def exitPrograma(self, ctx: compiladorParser.ProgramaContext):
        print("Fin del parsing")

        if ctx.parser.getNumberOfSyntaxErrors() == 0:
            self.ts.verificarNoUsadas()
            print(self.ts)

    def enterIwhile(self, ctx: compiladorParser.IwhileContext):
        print("  " * self.indent + "Comienza while")
        self.indent += 1

    def exitIwhile(self, ctx: compiladorParser.IwhileContext):
        self.indent -= 1
        print("  " * self.indent + "Fin while")

    def enterIfor(self, ctx: compiladorParser.IforContext):
        print("  " * self.indent + "Comienza for")
        self.ts.addContexto("for")
        self.indent += 1

    def exitIfor(self, ctx: compiladorParser.IforContext):
        self.indent -= 1
        self.ts.delContexto()
        print("  " * self.indent + "Fin for")

    # DECLARACIONES

    def enterDeclaracion(self, ctx: compiladorParser.DeclaracionContext):
        self.declaracion += 1

    def enterInic(self, ctx: compiladorParser.InicContext):
        ctx.simbolo = None

        if ctx.parser.getNumberOfSyntaxErrors():
            return

        padre = ctx.parentCtx
        identificador = padre.ID().getSymbol()

        while isinstance(padre, compiladorParser.ListavarContext):
            padre = padre.parentCtx

        ctx.simbolo = self.ts.declararVariable(
            identificador.text,
            padre.tipo().getText(),
            identificador.line
        )

    def exitInic(self, ctx: compiladorParser.InicContext):
        if ctx.simbolo is None or not ctx.ASIG() or ctx.parser.getNumberOfSyntaxErrors():
            return

        tipos = self.obtenerTipos(ctx.opal())
        tipo_valor = self.ts.inferirTipo(tipos)

        self.ts.inicializarVariable(
            ctx.simbolo,
            tipo_valor,
            ctx.start.line
        )

    # CONTROL DE NODOS

    def visitErrorNode(self, node: ErrorNode):
        print(" ---> ERROR")

    def enterEveryRule(self, ctx):
        self.numNodos += 1

    # CONTEXTOS

    def enterBloque(self, ctx):
        print("  " * self.indent + "Entrando a bloque")
        #self.ts.addContexto("bloque")
        #self.indent += 1
        padre = ctx.parentCtx

        if isinstance(padre, compiladorParser.DeclaracionDeFuncionContext):
            nombre = padre.ID().getText()
            tipo = padre.tipo().getText()

            parametros = [
                p.tipo().getText()
                for p in padre.parametros().parametro()
            ]

            self.ts.declararFuncion(nombre, tipo, parametros, padre.start.line,True)
            self.ts.addContexto(nombre)

        else:
            self.ts.addContexto("bloque")
        self.indent += 1

    def exitBloque(self, ctx):
        self.indent -= 1
        print("  " * self.indent + "Saliendo de bloque")
        self.ts.delContexto()

    # ASIGNACIONES

    def exitAsignacion(self, ctx: compiladorParser.AsignacionContext):
        if ctx.ID() is None or ctx.parser.getNumberOfSyntaxErrors():
            return

        nombre = ctx.ID().getText()
        linea = ctx.start.line

        if ctx.ASIG():
            tipos = self.obtenerTipos(ctx.opal())
            tipo_valor = self.ts.inferirTipo(tipos)

            self.ts.asignar(nombre, linea, tipo_valor=tipo_valor)
        else:
            self.ts.asignar(nombre, linea, incremento=True)
    def exitFactor(self, ctx: compiladorParser.FactorContext):
        if ctx.ID():
            self.ts.usarVariable(ctx.ID().getText(), ctx.start.line)

    def obtenerTipos(self, ctx):
        tipos = []
        if isinstance(ctx, compiladorParser.FactorContext):
            if ctx.NUMERO():
                return ["int"]
            if ctx.NUMERO_CON_PUNTO():
                return ["double"]
            if ctx.ID():
                return [self.ts.tipoVariable(ctx.ID().getText())]
            if ctx.llamadaFuncion():
                return [None]
        for hijo in ctx.getChildren():
            if hasattr(hijo, "getChildren"):
                tipos.extend(self.obtenerTipos(hijo))
        return tipos

    #FUNCIONES
    def exitPrototipoDeFuncion(self, ctx):
        nombre = ctx.ID().getText()
        tipo = ctx.tipo().getText()

        parametros = [
            p.tipo().getText()
            for p in ctx.parametros().parametro()
        ]

        self.ts.declararFuncion(nombre, tipo, parametros, ctx.start.line)
      



    def __str__(self):
        return "Se hicieron " + str(self.declaracion) + " declaraciones\n" + \
                "Se visitaron " + str(self.numNodos) + " nodos"