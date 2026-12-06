"""Descida recursiva. Cada método com nome de não terminal implementa sua regra."""
from .grammar import EOF, gramatica


class ErroSintatico(ValueError):
    pass


class Preditivo:
    def __init__(self, tokens, registrar):
        self.tokens = tokens
        self.pos = 0
        self.log = registrar
        self.g = gramatica(preditiva=True)

    @property
    def atual(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else EOF

    def regra(self, nome, *rhs):
        self.log(f"{nome}() em {self.pos}, olha {self.atual!r}: {nome} -> {' '.join(rhs) or 'ε'}")
        for simbolo in rhs:
            if simbolo in self.g.nonterminals:
                getattr(self, simbolo)()
            else:
                self.consome(simbolo)

    def consome(self, terminal):
        if self.atual != terminal:
            raise ErroSintatico(f"posição {self.pos}: esperava {terminal!r}, encontrou {self.atual!r}")
        self.log(f"consome {terminal!r}: {self.pos} -> {self.pos + 1}")
        self.pos += 1

    def vazio(self, nome):
        if self.atual not in self.g.follow[nome]:
            self.falha(nome)
        self.regra(nome)

    def falha(self, nome):
        raise ErroSintatico(f"posição {self.pos}: {nome} não tem produção para {self.atual!r}")

    def reconhecer(self):
        try:
            self.Inicio()
            if self.atual != EOF:
                raise ErroSintatico(f"posição {self.pos}: fim esperado, token extra {self.atual!r}")
        except ErroSintatico as erro:
            self.log(str(erro))
            return False
        self.log(f"fim na posição {self.pos}: entrada completa")
        return True

    def Inicio(self):
        if self.atual == "id":
            self.regra("Inicio", "Acao", ";")
        elif self.atual == ";":
            self.regra("Inicio", ";")
        elif self.atual == "{":
            self.regra("Inicio", "Bloco")
        elif self.atual == "int":
            self.regra("Inicio", "Programa")
        else:
            self.falha("Inicio")

    def Programa(self):
        self.regra("Programa", "int", "main", "(", ")", "Bloco")

    def Bloco(self):
        self.regra("Bloco", "{", "Lista", "}")

    def Lista(self):
        if self.atual in self.g.first["Comando"]:
            self.regra("Lista", "Comando", "Lista")
        else:
            self.vazio("Lista")

    def Comando(self):
        if self.atual in self.g.first["Tipo"]:
            self.regra("Comando", "Declaracao", ";")
        elif self.atual == "id":
            self.regra("Comando", "Acao", ";")
        elif self.atual == ";":
            self.regra("Comando", ";")
        elif self.atual == "if":
            self.regra("Comando", "Condicional")
        elif self.atual in {"while", "do", "for"}:
            self.regra("Comando", "Repeticao")
        elif self.atual == "return":
            self.regra("Comando", "return", "Expr", ";")
        elif self.atual == "{":
            self.regra("Comando", "Bloco")
        else:
            self.falha("Comando")

    def Acao(self):
        self.regra("Acao", "id", "Sufixo")

    def Sufixo(self):
        if self.atual == "(":
            self.regra("Sufixo", "(", ")")
        elif self.atual == "=":
            self.regra("Sufixo", "=", "Expr")
        else:
            self.vazio("Sufixo")

    def Declaracao(self):
        self.regra("Declaracao", "Tipo", "id", "Inicializacao")

    def Tipo(self):
        if self.atual not in {"int", "float", "double"}:
            self.falha("Tipo")
        self.regra("Tipo", self.atual)

    def Inicializacao(self):
        if self.atual == "=":
            self.regra("Inicializacao", "=", "Expr")
        else:
            self.vazio("Inicializacao")

    def Atribuicao(self):
        self.regra("Atribuicao", "id", "=", "Expr")

    def Condicional(self):
        self.regra("Condicional", "if", "(", "Expr", ")", "Bloco", "Senao")

    def Senao(self):
        if self.atual == "else":
            self.regra("Senao", "else", "Bloco")
        else:
            self.vazio("Senao")

    def Repeticao(self):
        if self.atual == "while":
            self.regra("Repeticao", "while", "(", "Expr", ")", "Bloco")
        elif self.atual == "do":
            self.regra("Repeticao", "do", "Bloco", "while", "(", "Expr", ")", ";")
        elif self.atual == "for":
            self.regra("Repeticao", "for", "(", "ParaInicio", ";", "ParaCondicao",
                       ";", "ParaPasso", ")", "Bloco")
        else:
            self.falha("Repeticao")

    def ParaInicio(self):
        if self.atual in self.g.first["Tipo"]:
            self.regra("ParaInicio", "Declaracao")
        elif self.atual == "id":
            self.regra("ParaInicio", "Atribuicao")
        else:
            self.vazio("ParaInicio")

    def ParaCondicao(self):
        if self.atual in self.g.first["Expr"]:
            self.regra("ParaCondicao", "Expr")
        else:
            self.vazio("ParaCondicao")

    def ParaPasso(self):
        if self.atual == "id":
            self.regra("ParaPasso", "Atribuicao")
        else:
            self.vazio("ParaPasso")

    def Expr(self):
        self.regra("Expr", "Ou")

    def cauda(self, nome, operadores, inferior):
        if self.atual in operadores:
            self.regra(nome, self.atual, inferior, nome)
        else:
            self.vazio(nome)

    def Ou(self):
        self.regra("Ou", "E", "OuResto")

    def OuResto(self):
        self.cauda("OuResto", {"||"}, "E")

    def E(self):
        self.regra("E", "Igualdade", "EResto")

    def EResto(self):
        self.cauda("EResto", {"&&"}, "Igualdade")

    def Igualdade(self):
        self.regra("Igualdade", "Relacao", "IgualdadeResto")

    def IgualdadeResto(self):
        self.cauda("IgualdadeResto", {"==", "!="}, "Relacao")

    def Relacao(self):
        self.regra("Relacao", "Soma", "RelacaoResto")

    def RelacaoResto(self):
        self.cauda("RelacaoResto", {"<", "<=", ">", ">="}, "Soma")

    def Soma(self):
        self.regra("Soma", "Produto", "SomaResto")

    def SomaResto(self):
        self.cauda("SomaResto", {"+", "-"}, "Produto")

    def Produto(self):
        self.regra("Produto", "Unario", "ProdutoResto")

    def ProdutoResto(self):
        self.cauda("ProdutoResto", {"*", "/", "%"}, "Unario")

    def Unario(self):
        if self.atual in {"!", "-", "+"}:
            self.regra("Unario", self.atual, "Unario")
        elif self.atual in self.g.first["Primario"]:
            self.regra("Unario", "Primario")
        else:
            self.falha("Unario")

    def Primario(self):
        if self.atual == "(":
            self.regra("Primario", "(", "Expr", ")")
        elif self.atual in {"id", "num_int", "num_real"}:
            self.regra("Primario", self.atual)
        else:
            self.falha("Primario")
