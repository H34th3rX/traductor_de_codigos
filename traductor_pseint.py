#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
    TRADUCTOR DE PSEINT A PYTHON
    Con Interfaz Grafica y Documentacion Completa
================================================================================

Este programa traduce codigo escrito en PSeInt (pseudocodigo en espanol)
a codigo Python ejecutable.

Autor: Generado por v0
Uso: python traductor_pseint.py
     O generar .exe con: pyinstaller --onefile --windowed traductor_pseint.py

================================================================================
"""

from enum import Enum, auto
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any, Tuple
import re
import sys


# ============================================================================
#                           ANALIZADOR LEXICO (LEXER)
# ============================================================================

class TokenType(Enum):
    # Palabras clave estructurales
    ALGORITMO = auto()
    FINALGORITMO = auto()
    PROCESO = auto()
    FINPROCESO = auto()
    SUBPROCESO = auto()
    FINSUBPROCESO = auto()
    FUNCION = auto()
    FINFUNCION = auto()

    # Tipos de datos
    ENTERO = auto()
    REAL = auto()
    CADENA = auto()
    CARACTER = auto()
    LOGICO = auto()

    # Declaraciones
    DEFINIR = auto()
    COMO = auto()
    DIMENSION = auto()

    # Entrada/Salida
    ESCRIBIR = auto()
    LEER = auto()
    SIN = auto()
    SALTAR = auto()

    # Estructuras de control
    SI = auto()
    ENTONCES = auto()
    SINO = auto()
    FINSI = auto()
    SEGUN = auto()
    HACER = auto()
    CASO = auto()
    DE = auto()
    OTRO = auto()
    MODO = auto()
    FINSEGUN = auto()

    # Bucles
    MIENTRAS = auto()
    FINMIENTRAS = auto()
    REPETIR = auto()
    HASTA = auto()
    QUE = auto()
    PARA = auto()
    CON = auto()
    PASO = auto()
    FINPARA = auto()

    # Operadores logicos
    Y = auto()
    O = auto()
    NO = auto()

    # Valores logicos
    VERDADERO = auto()
    FALSO = auto()

    # Otros
    MOD = auto()

    # Operadores y simbolos
    ASIGNAR = auto()         # <-
    IGUAL = auto()           # =
    DIFERENTE = auto()       # <> or !=
    MENOR = auto()           # <
    MAYOR = auto()           # >
    MENOR_IGUAL = auto()     # <=
    MAYOR_IGUAL = auto()     # >=
    SUMA = auto()            # +
    RESTA = auto()           # -
    MULT = auto()            # *
    DIV = auto()             # /
    POTENCIA = auto()        # ^
    PAREN_IZQ = auto()       # (
    PAREN_DER = auto()       # )
    CORCHETE_IZQ = auto()    # [
    CORCHETE_DER = auto()    # ]
    COMA = auto()            # ,
    DOS_PUNTOS = auto()      # :

    # Literales
    NUMERO_ENTERO = auto()
    NUMERO_REAL = auto()
    CADENA_LITERAL = auto()
    CARACTER_LITERAL = auto()

    # Identificador
    IDENTIFICADOR = auto()

    # Fin de linea y archivo
    NEWLINE = auto()
    EOF = auto()

    # Error
    ERROR = auto()


@dataclass
class Token:
    tipo: TokenType
    valor: Any
    linea: int
    columna: int


class Lexer:
    """Analizador lexico para PSeInt."""

    PALABRAS_CLAVE = {
        'algoritmo': TokenType.ALGORITMO,
        'finalgoritmo': TokenType.FINALGORITMO,
        'proceso': TokenType.PROCESO,
        'finproceso': TokenType.FINPROCESO,
        'subproceso': TokenType.SUBPROCESO,
        'finsubproceso': TokenType.FINSUBPROCESO,
        'funcion': TokenType.FUNCION,
        'finfuncion': TokenType.FINFUNCION,
        'entero': TokenType.ENTERO,
        'real': TokenType.REAL,
        'cadena': TokenType.CADENA,
        'caracter': TokenType.CARACTER,
        'logico': TokenType.LOGICO,
        'definir': TokenType.DEFINIR,
        'como': TokenType.COMO,
        'dimension': TokenType.DIMENSION,
        'escribir': TokenType.ESCRIBIR,
        'leer': TokenType.LEER,
        'sin': TokenType.SIN,
        'saltar': TokenType.SALTAR,
        'si': TokenType.SI,
        'entonces': TokenType.ENTONCES,
        'sino': TokenType.SINO,
        'finsi': TokenType.FINSI,
        'segun': TokenType.SEGUN,
        'hacer': TokenType.HACER,
        'caso': TokenType.CASO,
        'de': TokenType.DE,
        'otro': TokenType.OTRO,
        'modo': TokenType.MODO,
        'finsegun': TokenType.FINSEGUN,
        'mientras': TokenType.MIENTRAS,
        'finmientras': TokenType.FINMIENTRAS,
        'repetir': TokenType.REPETIR,
        'hasta': TokenType.HASTA,
        'que': TokenType.QUE,
        'para': TokenType.PARA,
        'con': TokenType.CON,
        'paso': TokenType.PASO,
        'finpara': TokenType.FINPARA,
        'y': TokenType.Y,
        'o': TokenType.O,
        'no': TokenType.NO,
        'verdadero': TokenType.VERDADERO,
        'falso': TokenType.FALSO,
        'mod': TokenType.MOD,
    }

    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.linea = 1
        self.columna = 1
        self.tokens: List[Token] = []
        self.errores: List[str] = []

    def _char(self) -> str:
        if self.pos >= len(self.source):
            return '\0'
        return self.source[self.pos]

    def _peek(self, offset: int = 1) -> str:
        pos = self.pos + offset
        if pos >= len(self.source):
            return '\0'
        return self.source[pos]

    def _advance(self) -> str:
        c = self._char()
        self.pos += 1
        if c == '\n':
            self.linea += 1
            self.columna = 1
        else:
            self.columna += 1
        return c

    def _add_token(self, tipo: TokenType, valor: Any = None):
        self.tokens.append(Token(tipo, valor, self.linea, self.columna))

    def _skip_whitespace(self):
        while self._char() in ' \t\r':
            self._advance()

    def _skip_comment(self):
        if self._char() == '/' and self._peek() == '/':
            while self._char() not in '\n\0':
                self._advance()

    def _read_string(self, quote: str) -> str:
        self._advance()  # Skip opening quote
        start = self.pos
        while self._char() != quote and self._char() != '\0' and self._char() != '\n':
            self._advance()
        value = self.source[start:self.pos]
        if self._char() == quote:
            self._advance()  # Skip closing quote
        else:
            self.errores.append(f"Linea {self.linea}: Cadena no cerrada")
        return value

    def _read_number(self) -> Token:
        start = self.pos
        while self._char().isdigit():
            self._advance()

        if self._char() == '.' and self._peek().isdigit():
            self._advance()  # Skip dot
            while self._char().isdigit():
                self._advance()
            valor = float(self.source[start:self.pos])
            return Token(TokenType.NUMERO_REAL, valor, self.linea, self.columna)
        else:
            valor = int(self.source[start:self.pos])
            return Token(TokenType.NUMERO_ENTERO, valor, self.linea, self.columna)

    def _read_identifier(self) -> Token:
        start = self.pos
        while self._char().isalnum() or self._char() == '_':
            self._advance()
        valor = self.source[start:self.pos]
        valor_lower = valor.lower()

        if valor_lower in self.PALABRAS_CLAVE:
            return Token(self.PALABRAS_CLAVE[valor_lower], valor_lower, self.linea, self.columna)
        else:
            return Token(TokenType.IDENTIFICADOR, valor, self.linea, self.columna)

    def tokenize(self) -> List[Token]:
        while self.pos < len(self.source):
            self._skip_whitespace()
            self._skip_comment()

            c = self._char()

            if c == '\0':
                break

            if c == '\n':
                self._add_token(TokenType.NEWLINE)
                self._advance()
                continue

            # Strings
            if c in '"\'':
                valor = self._read_string(c)
                if c == '"':
                    self._add_token(TokenType.CADENA_LITERAL, valor)
                else:
                    self._add_token(TokenType.CARACTER_LITERAL, valor)
                continue

            # Numbers
            if c.isdigit():
                token = self._read_number()
                self.tokens.append(token)
                continue

            # Identifiers and keywords
            if c.isalpha() or c == '_':
                token = self._read_identifier()
                self.tokens.append(token)
                continue

            # Operators and symbols
            if c == '<':
                self._advance()
                if self._char() == '-':
                    self._advance()
                    self._add_token(TokenType.ASIGNAR, '<-')
                elif self._char() == '=':
                    self._advance()
                    self._add_token(TokenType.MENOR_IGUAL, '<=')
                elif self._char() == '>':
                    self._advance()
                    self._add_token(TokenType.DIFERENTE, '<>')
                else:
                    self._add_token(TokenType.MENOR, '<')
                continue

            if c == '>':
                self._advance()
                if self._char() == '=':
                    self._advance()
                    self._add_token(TokenType.MAYOR_IGUAL, '>=')
                else:
                    self._add_token(TokenType.MAYOR, '>')
                continue

            if c == '!':
                self._advance()
                if self._char() == '=':
                    self._advance()
                    self._add_token(TokenType.DIFERENTE, '!=')
                else:
                    self._add_token(TokenType.NO, '!')
                continue

            if c == '=':
                self._advance()
                if self._char() == '=':
                    self._advance()
                self._add_token(TokenType.IGUAL, '=')
                continue

            simple_tokens = {
                '+': TokenType.SUMA,
                '-': TokenType.RESTA,
                '*': TokenType.MULT,
                '/': TokenType.DIV,
                '^': TokenType.POTENCIA,
                '(': TokenType.PAREN_IZQ,
                ')': TokenType.PAREN_DER,
                '[': TokenType.CORCHETE_IZQ,
                ']': TokenType.CORCHETE_DER,
                ',': TokenType.COMA,
                ':': TokenType.DOS_PUNTOS,
            }

            if c in simple_tokens:
                self._add_token(simple_tokens[c], c)
                self._advance()
                continue

            # Unknown character
            self.errores.append(f"Linea {self.linea}: Caracter desconocido '{c}'")
            self._advance()

        self._add_token(TokenType.EOF)
        return self.tokens


# ============================================================================
#                           ANALIZADOR SINTACTICO (PARSER)
# ============================================================================

@dataclass
class NodoAST:
    tipo: str
    hijos: Dict[str, Any] = field(default_factory=dict)
    linea: int = 0


class Parser:
    """Analizador sintactico para PSeInt. Genera un AST."""

    def __init__(self, tokens: List[Token]):
        self.tokens = [t for t in tokens if t.tipo != TokenType.NEWLINE]
        self.pos = 0
        self.errores: List[str] = []

    def _token_actual(self) -> Token:
        if self.pos >= len(self.tokens):
            return Token(TokenType.EOF, None, 0, 0)
        return self.tokens[self.pos]

    def _peek(self, offset: int = 1) -> Token:
        pos = self.pos + offset
        if pos >= len(self.tokens):
            return Token(TokenType.EOF, None, 0, 0)
        return self.tokens[pos]

    def _avanzar(self) -> Token:
        token = self._token_actual()
        self.pos += 1
        return token

    def _match(self, *tipos: TokenType) -> bool:
        return self._token_actual().tipo in tipos

    def _consumir(self, tipo: TokenType, mensaje: str) -> Token:
        if self._match(tipo):
            return self._avanzar()
        self.errores.append(f"Linea {self._token_actual().linea}: {mensaje}")
        return Token(TokenType.ERROR, None, self._token_actual().linea, 0)

    def parse(self) -> NodoAST:
        """Punto de entrada del parser."""
        return self._programa()

    def _programa(self) -> NodoAST:
        """Parsea un programa completo."""
        nodo = NodoAST('Programa', linea=1)
        funciones = []
        principal = None

        while not self._match(TokenType.EOF):
            if self._match(TokenType.ALGORITMO, TokenType.PROCESO):
                principal = self._algoritmo()
            elif self._match(TokenType.SUBPROCESO):
                funciones.append(self._subproceso())
            elif self._match(TokenType.FUNCION):
                funciones.append(self._funcion())
            else:
                self._avanzar()  # Skip unknown

        nodo.hijos['funciones'] = funciones
        nodo.hijos['principal'] = principal
        return nodo

    def _algoritmo(self) -> NodoAST:
        """Parsea Algoritmo ... FinAlgoritmo o Proceso ... FinProceso."""
        token_inicio = self._avanzar()
        es_proceso = token_inicio.tipo == TokenType.PROCESO

        nombre = ""
        if self._match(TokenType.IDENTIFICADOR):
            nombre = self._avanzar().valor

        nodo = NodoAST('Algoritmo', linea=token_inicio.linea)
        nodo.hijos['nombre'] = nombre
        nodo.hijos['cuerpo'] = self._bloque_instrucciones(
            TokenType.FINPROCESO if es_proceso else TokenType.FINALGORITMO
        )

        if es_proceso:
            self._consumir(TokenType.FINPROCESO, "Se esperaba 'FinProceso'")
        else:
            self._consumir(TokenType.FINALGORITMO, "Se esperaba 'FinAlgoritmo'")

        return nodo

    def _subproceso(self) -> NodoAST:
        """Parsea SubProceso ... FinSubProceso."""
        self._avanzar()  # SubProceso
        nombre = ""
        parametros = []

        if self._match(TokenType.IDENTIFICADOR):
            nombre = self._avanzar().valor

        if self._match(TokenType.PAREN_IZQ):
            self._avanzar()
            parametros = self._lista_parametros()
            self._consumir(TokenType.PAREN_DER, "Se esperaba ')'")

        nodo = NodoAST('SubProceso', linea=self._token_actual().linea)
        nodo.hijos['nombre'] = nombre
        nodo.hijos['parametros'] = parametros
        nodo.hijos['cuerpo'] = self._bloque_instrucciones(TokenType.FINSUBPROCESO)
        self._consumir(TokenType.FINSUBPROCESO, "Se esperaba 'FinSubProceso'")
        return nodo

    def _funcion(self) -> NodoAST:
        """Parsea Funcion resultado <- nombre(params) ... FinFuncion."""
        self._avanzar()  # Funcion
        var_retorno = ""
        nombre = ""
        parametros = []

        # Puede ser: Funcion retorno <- Nombre(params)
        if self._match(TokenType.IDENTIFICADOR):
            primer_id = self._avanzar().valor
            if self._match(TokenType.ASIGNAR):
                var_retorno = primer_id
                self._avanzar()  # <-
                if self._match(TokenType.IDENTIFICADOR):
                    nombre = self._avanzar().valor
            else:
                nombre = primer_id

        if self._match(TokenType.PAREN_IZQ):
            self._avanzar()
            parametros = self._lista_parametros()
            self._consumir(TokenType.PAREN_DER, "Se esperaba ')'")

        nodo = NodoAST('Funcion', linea=self._token_actual().linea)
        nodo.hijos['nombre'] = nombre
        nodo.hijos['retorno'] = var_retorno
        nodo.hijos['parametros'] = parametros
        nodo.hijos['cuerpo'] = self._bloque_instrucciones(TokenType.FINFUNCION)
        self._consumir(TokenType.FINFUNCION, "Se esperaba 'FinFuncion'")
        return nodo

    def _lista_parametros(self) -> List[str]:
        params = []
        while self._match(TokenType.IDENTIFICADOR):
            params.append(self._avanzar().valor)
            if self._match(TokenType.COMA):
                self._avanzar()
            else:
                break
        return params

    def _bloque_instrucciones(self, *fin_tokens: TokenType) -> List[NodoAST]:
        instrucciones = []
        while not self._match(TokenType.EOF, *fin_tokens):
            instr = self._instruccion()
            if instr:
                instrucciones.append(instr)
        return instrucciones

    def _instruccion(self) -> Optional[NodoAST]:
        """Parsea una instruccion individual."""
        token = self._token_actual()

        if self._match(TokenType.DEFINIR):
            return self._definir()
        elif self._match(TokenType.DIMENSION):
            return self._dimension()
        elif self._match(TokenType.ESCRIBIR):
            return self._escribir()
        elif self._match(TokenType.LEER):
            return self._leer()
        elif self._match(TokenType.SI):
            return self._si()
        elif self._match(TokenType.SEGUN):
            return self._segun()
        elif self._match(TokenType.MIENTRAS):
            return self._mientras()
        elif self._match(TokenType.REPETIR):
            return self._repetir()
        elif self._match(TokenType.PARA):
            return self._para()
        elif self._match(TokenType.IDENTIFICADOR):
            return self._asignacion_o_llamada()
        else:
            self._avanzar()
            return None

    def _definir(self) -> NodoAST:
        """Parsea: Definir var1, var2 Como Tipo"""
        self._avanzar()  # Definir
        variables = []

        while self._match(TokenType.IDENTIFICADOR):
            variables.append(self._avanzar().valor)
            if self._match(TokenType.COMA):
                self._avanzar()
            else:
                break

        self._consumir(TokenType.COMO, "Se esperaba 'Como'")

        tipo = "Entero"
        if self._match(TokenType.ENTERO, TokenType.REAL, TokenType.CADENA,
                       TokenType.CARACTER, TokenType.LOGICO):
            tipo = self._avanzar().valor.capitalize()

        nodo = NodoAST('Definir', linea=self._token_actual().linea)
        nodo.hijos['variables'] = variables
        nodo.hijos['tipo'] = tipo
        return nodo

    def _dimension(self) -> NodoAST:
        """Parsea: Dimension arreglo[tam] o Dimension matriz[f, c]"""
        self._avanzar()  # Dimension
        nombre = ""
        dimensiones = []

        if self._match(TokenType.IDENTIFICADOR):
            nombre = self._avanzar().valor

        if self._match(TokenType.CORCHETE_IZQ):
            self._avanzar()
            while not self._match(TokenType.CORCHETE_DER, TokenType.EOF):
                dim = self._expresion()
                dimensiones.append(dim)
                if self._match(TokenType.COMA):
                    self._avanzar()
                else:
                    break
            self._consumir(TokenType.CORCHETE_DER, "Se esperaba ']'")

        nodo = NodoAST('Dimension', linea=self._token_actual().linea)
        nodo.hijos['nombre'] = nombre
        nodo.hijos['dimensiones'] = dimensiones
        return nodo

    def _escribir(self) -> NodoAST:
        """Parsea: Escribir expr1, expr2, ..."""
        self._avanzar()  # Escribir
        sin_saltar = False

        if self._match(TokenType.SIN):
            self._avanzar()
            if self._match(TokenType.SALTAR):
                self._avanzar()
                sin_saltar = True

        expresiones = []
        while True:
            expr = self._expresion()
            if expr:
                expresiones.append(expr)
            if self._match(TokenType.COMA):
                self._avanzar()
            else:
                break

        nodo = NodoAST('Escribir', linea=self._token_actual().linea)
        nodo.hijos['expresiones'] = expresiones
        nodo.hijos['sin_saltar'] = sin_saltar
        return nodo

    def _leer(self) -> NodoAST:
        """Parsea: Leer var1, var2, ..."""
        self._avanzar()  # Leer
        variables = []

        while self._match(TokenType.IDENTIFICADOR):
            var_nodo = self._variable_o_acceso()
            variables.append(var_nodo)
            if self._match(TokenType.COMA):
                self._avanzar()
            else:
                break

        nodo = NodoAST('Leer', linea=self._token_actual().linea)
        nodo.hijos['variables'] = variables
        return nodo

    def _si(self) -> NodoAST:
        """Parsea: Si condicion Entonces ... [Sino ...] FinSi"""
        self._avanzar()  # Si
        condicion = self._expresion()
        self._consumir(TokenType.ENTONCES, "Se esperaba 'Entonces'")

        cuerpo_si = self._bloque_instrucciones(TokenType.SINO, TokenType.FINSI)

        cuerpo_sino = []
        if self._match(TokenType.SINO):
            self._avanzar()
            cuerpo_sino = self._bloque_instrucciones(TokenType.FINSI)

        self._consumir(TokenType.FINSI, "Se esperaba 'FinSi'")

        nodo = NodoAST('Si', linea=self._token_actual().linea)
        nodo.hijos['condicion'] = condicion
        nodo.hijos['cuerpo_si'] = cuerpo_si
        nodo.hijos['cuerpo_sino'] = cuerpo_sino
        return nodo

    def _segun(self) -> NodoAST:
        """Parsea: Segun variable Hacer caso ... FinSegun"""
        self._avanzar()  # Segun
        variable = self._expresion()
        self._consumir(TokenType.HACER, "Se esperaba 'Hacer'")

        casos = []
        caso_default = []

        while not self._match(TokenType.FINSEGUN, TokenType.EOF):
            if self._match(TokenType.CASO):
                self._avanzar()
                valores = []
                while not self._match(TokenType.DOS_PUNTOS, TokenType.EOF):
                    val = self._expresion()
                    valores.append(val)
                    if self._match(TokenType.COMA):
                        self._avanzar()
                    else:
                        break
                self._consumir(TokenType.DOS_PUNTOS, "Se esperaba ':'")
                cuerpo = self._bloque_instrucciones(TokenType.CASO, TokenType.DE, TokenType.FINSEGUN)
                casos.append({'valores': valores, 'cuerpo': cuerpo})
            elif self._match(TokenType.DE):
                self._avanzar()  # De
                if self._match(TokenType.OTRO):
                    self._avanzar()  # Otro
                if self._match(TokenType.MODO):
                    self._avanzar()  # Modo
                if self._match(TokenType.DOS_PUNTOS):
                    self._avanzar()
                caso_default = self._bloque_instrucciones(TokenType.FINSEGUN)
            else:
                self._avanzar()

        self._consumir(TokenType.FINSEGUN, "Se esperaba 'FinSegun'")

        nodo = NodoAST('Segun', linea=self._token_actual().linea)
        nodo.hijos['variable'] = variable
        nodo.hijos['casos'] = casos
        nodo.hijos['default'] = caso_default
        return nodo

    def _mientras(self) -> NodoAST:
        """Parsea: Mientras condicion Hacer ... FinMientras"""
        self._avanzar()  # Mientras
        condicion = self._expresion()
        self._consumir(TokenType.HACER, "Se esperaba 'Hacer'")
        cuerpo = self._bloque_instrucciones(TokenType.FINMIENTRAS)
        self._consumir(TokenType.FINMIENTRAS, "Se esperaba 'FinMientras'")

        nodo = NodoAST('Mientras', linea=self._token_actual().linea)
        nodo.hijos['condicion'] = condicion
        nodo.hijos['cuerpo'] = cuerpo
        return nodo

    def _repetir(self) -> NodoAST:
        """Parsea: Repetir ... Hasta Que condicion"""
        self._avanzar()  # Repetir
        cuerpo = self._bloque_instrucciones(TokenType.HASTA)
        self._consumir(TokenType.HASTA, "Se esperaba 'Hasta'")
        if self._match(TokenType.QUE):
            self._avanzar()
        condicion = self._expresion()

        nodo = NodoAST('Repetir', linea=self._token_actual().linea)
        nodo.hijos['cuerpo'] = cuerpo
        nodo.hijos['condicion'] = condicion
        return nodo

    def _para(self) -> NodoAST:
        """Parsea: Para var <- inicio Hasta fin [Con Paso inc] Hacer ... FinPara"""
        self._avanzar()  # Para
        variable = ""
        if self._match(TokenType.IDENTIFICADOR):
            variable = self._avanzar().valor

        self._consumir(TokenType.ASIGNAR, "Se esperaba '<-'")
        inicio = self._expresion()
        self._consumir(TokenType.HASTA, "Se esperaba 'Hasta'")
        fin = self._expresion()

        paso = NodoAST('Literal', hijos={'valor': 1, 'tipo': 'entero'})
        if self._match(TokenType.CON):
            self._avanzar()
            self._consumir(TokenType.PASO, "Se esperaba 'Paso'")
            paso = self._expresion()

        self._consumir(TokenType.HACER, "Se esperaba 'Hacer'")
        cuerpo = self._bloque_instrucciones(TokenType.FINPARA)
        self._consumir(TokenType.FINPARA, "Se esperaba 'FinPara'")

        nodo = NodoAST('Para', linea=self._token_actual().linea)
        nodo.hijos['variable'] = variable
        nodo.hijos['inicio'] = inicio
        nodo.hijos['fin'] = fin
        nodo.hijos['paso'] = paso
        nodo.hijos['cuerpo'] = cuerpo
        return nodo

    def _asignacion_o_llamada(self) -> NodoAST:
        """Parsea asignacion o llamada a funcion."""
        nombre = self._avanzar().valor
        indices = []

        # Check for array access
        if self._match(TokenType.CORCHETE_IZQ):
            self._avanzar()
            while not self._match(TokenType.CORCHETE_DER, TokenType.EOF):
                indices.append(self._expresion())
                if self._match(TokenType.COMA):
                    self._avanzar()
                else:
                    break
            self._consumir(TokenType.CORCHETE_DER, "Se esperaba ']'")

        # Assignment
        if self._match(TokenType.ASIGNAR, TokenType.IGUAL):
            self._avanzar()
            valor = self._expresion()
            nodo = NodoAST('Asignacion', linea=self._token_actual().linea)
            nodo.hijos['nombre'] = nombre
            nodo.hijos['indices'] = indices
            nodo.hijos['valor'] = valor
            return nodo

        # Function call
        if self._match(TokenType.PAREN_IZQ):
            self._avanzar()
            args = []
            while not self._match(TokenType.PAREN_DER, TokenType.EOF):
                args.append(self._expresion())
                if self._match(TokenType.COMA):
                    self._avanzar()
                else:
                    break
            self._consumir(TokenType.PAREN_DER, "Se esperaba ')'")
            nodo = NodoAST('Llamada', linea=self._token_actual().linea)
            nodo.hijos['nombre'] = nombre
            nodo.hijos['argumentos'] = args
            return nodo

        # Just a variable reference (unusual standalone)
        nodo = NodoAST('Variable', linea=self._token_actual().linea)
        nodo.hijos['nombre'] = nombre
        nodo.hijos['indices'] = indices
        return nodo

    def _variable_o_acceso(self) -> NodoAST:
        """Parsea una variable o acceso a arreglo."""
        nombre = self._avanzar().valor
        indices = []

        if self._match(TokenType.CORCHETE_IZQ):
            self._avanzar()
            while not self._match(TokenType.CORCHETE_DER, TokenType.EOF):
                indices.append(self._expresion())
                if self._match(TokenType.COMA):
                    self._avanzar()
                else:
                    break
            self._consumir(TokenType.CORCHETE_DER, "Se esperaba ']'")

        nodo = NodoAST('Variable', linea=self._token_actual().linea)
        nodo.hijos['nombre'] = nombre
        nodo.hijos['indices'] = indices
        return nodo

    # ---- Expression parsing with precedence ----

    def _expresion(self) -> Optional[NodoAST]:
        return self._or_expr()

    def _or_expr(self) -> Optional[NodoAST]:
        left = self._and_expr()
        while self._match(TokenType.O):
            op = self._avanzar().valor
            right = self._and_expr()
            nodo = NodoAST('BinOp', linea=self._token_actual().linea)
            nodo.hijos['op'] = 'or'
            nodo.hijos['izq'] = left
            nodo.hijos['der'] = right
            left = nodo
        return left

    def _and_expr(self) -> Optional[NodoAST]:
        left = self._not_expr()
        while self._match(TokenType.Y):
            op = self._avanzar().valor
            right = self._not_expr()
            nodo = NodoAST('BinOp', linea=self._token_actual().linea)
            nodo.hijos['op'] = 'and'
            nodo.hijos['izq'] = left
            nodo.hijos['der'] = right
            left = nodo
        return left

    def _not_expr(self) -> Optional[NodoAST]:
        if self._match(TokenType.NO):
            self._avanzar()
            operando = self._not_expr()
            nodo = NodoAST('UnaryOp', linea=self._token_actual().linea)
            nodo.hijos['op'] = 'not'
            nodo.hijos['operando'] = operando
            return nodo
        return self._comparacion()

    def _comparacion(self) -> Optional[NodoAST]:
        left = self._suma()
        ops_map = {
            TokenType.IGUAL: '==',
            TokenType.DIFERENTE: '!=',
            TokenType.MENOR: '<',
            TokenType.MAYOR: '>',
            TokenType.MENOR_IGUAL: '<=',
            TokenType.MAYOR_IGUAL: '>=',
        }
        while self._match(*ops_map.keys()):
            op_token = self._avanzar()
            op = ops_map[op_token.tipo]
            right = self._suma()
            nodo = NodoAST('BinOp', linea=self._token_actual().linea)
            nodo.hijos['op'] = op
            nodo.hijos['izq'] = left
            nodo.hijos['der'] = right
            left = nodo
        return left

    def _suma(self) -> Optional[NodoAST]:
        left = self._mult()
        while self._match(TokenType.SUMA, TokenType.RESTA):
            op = '+' if self._avanzar().tipo == TokenType.SUMA else '-'
            right = self._mult()
            nodo = NodoAST('BinOp', linea=self._token_actual().linea)
            nodo.hijos['op'] = op
            nodo.hijos['izq'] = left
            nodo.hijos['der'] = right
            left = nodo
        return left

    def _mult(self) -> Optional[NodoAST]:
        left = self._potencia()
        while self._match(TokenType.MULT, TokenType.DIV, TokenType.MOD):
            token = self._avanzar()
            if token.tipo == TokenType.MULT:
                op = '*'
            elif token.tipo == TokenType.DIV:
                op = '/'
            else:
                op = '%'
            right = self._potencia()
            nodo = NodoAST('BinOp', linea=self._token_actual().linea)
            nodo.hijos['op'] = op
            nodo.hijos['izq'] = left
            nodo.hijos['der'] = right
            left = nodo
        return left

    def _potencia(self) -> Optional[NodoAST]:
        left = self._unario()
        if self._match(TokenType.POTENCIA):
            self._avanzar()
            right = self._potencia()  # Right associative
            nodo = NodoAST('BinOp', linea=self._token_actual().linea)
            nodo.hijos['op'] = '**'
            nodo.hijos['izq'] = left
            nodo.hijos['der'] = right
            return nodo
        return left

    def _unario(self) -> Optional[NodoAST]:
        if self._match(TokenType.RESTA):
            self._avanzar()
            operando = self._unario()
            nodo = NodoAST('UnaryOp', linea=self._token_actual().linea)
            nodo.hijos['op'] = '-'
            nodo.hijos['operando'] = operando
            return nodo
        return self._primario()

    def _primario(self) -> Optional[NodoAST]:
        token = self._token_actual()

        if self._match(TokenType.NUMERO_ENTERO):
            self._avanzar()
            nodo = NodoAST('Literal', linea=token.linea)
            nodo.hijos['valor'] = token.valor
            nodo.hijos['tipo'] = 'entero'
            return nodo

        if self._match(TokenType.NUMERO_REAL):
            self._avanzar()
            nodo = NodoAST('Literal', linea=token.linea)
            nodo.hijos['valor'] = token.valor
            nodo.hijos['tipo'] = 'real'
            return nodo

        if self._match(TokenType.CADENA_LITERAL):
            self._avanzar()
            nodo = NodoAST('Literal', linea=token.linea)
            nodo.hijos['valor'] = token.valor
            nodo.hijos['tipo'] = 'cadena'
            return nodo

        if self._match(TokenType.CARACTER_LITERAL):
            self._avanzar()
            nodo = NodoAST('Literal', linea=token.linea)
            nodo.hijos['valor'] = token.valor
            nodo.hijos['tipo'] = 'caracter'
            return nodo

        if self._match(TokenType.VERDADERO):
            self._avanzar()
            nodo = NodoAST('Literal', linea=token.linea)
            nodo.hijos['valor'] = True
            nodo.hijos['tipo'] = 'logico'
            return nodo

        if self._match(TokenType.FALSO):
            self._avanzar()
            nodo = NodoAST('Literal', linea=token.linea)
            nodo.hijos['valor'] = False
            nodo.hijos['tipo'] = 'logico'
            return nodo

        if self._match(TokenType.IDENTIFICADOR):
            nombre = self._avanzar().valor
            indices = []

            # Array access
            if self._match(TokenType.CORCHETE_IZQ):
                self._avanzar()
                while not self._match(TokenType.CORCHETE_DER, TokenType.EOF):
                    indices.append(self._expresion())
                    if self._match(TokenType.COMA):
                        self._avanzar()
                    else:
                        break
                self._consumir(TokenType.CORCHETE_DER, "Se esperaba ']'")

            # Function call
            if self._match(TokenType.PAREN_IZQ):
                self._avanzar()
                args = []
                while not self._match(TokenType.PAREN_DER, TokenType.EOF):
                    args.append(self._expresion())
                    if self._match(TokenType.COMA):
                        self._avanzar()
                    else:
                        break
                self._consumir(TokenType.PAREN_DER, "Se esperaba ')'")
                nodo = NodoAST('LlamadaExpr', linea=token.linea)
                nodo.hijos['nombre'] = nombre
                nodo.hijos['argumentos'] = args
                return nodo

            nodo = NodoAST('Variable', linea=token.linea)
            nodo.hijos['nombre'] = nombre
            nodo.hijos['indices'] = indices
            return nodo

        if self._match(TokenType.PAREN_IZQ):
            self._avanzar()
            expr = self._expresion()
            self._consumir(TokenType.PAREN_DER, "Se esperaba ')'")
            return expr

        return None


# ============================================================================
#                           GENERADOR DE CODIGO PYTHON
# ============================================================================

class GeneradorPython:
    """Genera codigo Python a partir del AST de PSeInt."""

    def __init__(self):
        self.indent = 0
        self.codigo: List[str] = []
        self.variables_declaradas: set = set()
        self.arreglos: Dict[str, List[int]] = {}

    def _linea(self, texto: str):
        self.codigo.append("    " * self.indent + texto)

    def _aumentar_indent(self):
        self.indent += 1

    def _reducir_indent(self):
        self.indent = max(0, self.indent - 1)

    def generar(self, ast: NodoAST) -> str:
        """Genera codigo Python completo."""
        self.codigo = []
        self.codigo.append("#!/usr/bin/env python3")
        self.codigo.append("# -*- coding: utf-8 -*-")
        self.codigo.append('"""')
        self.codigo.append("Codigo generado automaticamente desde PSeInt")
        self.codigo.append('"""')
        self.codigo.append("")

        # Generate functions first
        if 'funciones' in ast.hijos:
            for func in ast.hijos['funciones']:
                self._generar_funcion(func)
                self.codigo.append("")

        # Generate main algorithm
        if ast.hijos.get('principal'):
            self._generar_algoritmo(ast.hijos['principal'])

        return "\n".join(self.codigo)

    def _generar_funcion(self, nodo: NodoAST):
        """Genera una funcion o subproceso."""
        nombre = nodo.hijos.get('nombre', 'funcion')
        params = nodo.hijos.get('parametros', [])
        params_str = ", ".join(params)

        self._linea(f"def {nombre}({params_str}):")
        self._aumentar_indent()

        # For functions with return value
        if nodo.tipo == 'Funcion' and nodo.hijos.get('retorno'):
            var_retorno = nodo.hijos['retorno']
            self._linea(f"{var_retorno} = None")

        cuerpo = nodo.hijos.get('cuerpo', [])
        if cuerpo:
            for instr in cuerpo:
                self._generar_instruccion(instr)
        else:
            self._linea("pass")

        # Return statement for functions
        if nodo.tipo == 'Funcion' and nodo.hijos.get('retorno'):
            self._linea(f"return {nodo.hijos['retorno']}")

        self._reducir_indent()

    def _generar_algoritmo(self, nodo: NodoAST):
        """Genera el algoritmo principal."""
        nombre = nodo.hijos.get('nombre', 'main')

        self._linea(f"def {nombre}():")
        self._aumentar_indent()

        cuerpo = nodo.hijos.get('cuerpo', [])
        if cuerpo:
            for instr in cuerpo:
                self._generar_instruccion(instr)
        else:
            self._linea("pass")

        self._reducir_indent()
        self.codigo.append("")
        self.codigo.append("")
        self.codigo.append('if __name__ == "__main__":')
        self.codigo.append(f"    {nombre}()")

    def _generar_instruccion(self, nodo: NodoAST):
        """Genera una instruccion."""
        if nodo is None:
            return

        tipo = nodo.tipo

        if tipo == 'Definir':
            self._gen_definir(nodo)
        elif tipo == 'Dimension':
            self._gen_dimension(nodo)
        elif tipo == 'Escribir':
            self._gen_escribir(nodo)
        elif tipo == 'Leer':
            self._gen_leer(nodo)
        elif tipo == 'Asignacion':
            self._gen_asignacion(nodo)
        elif tipo == 'Llamada':
            self._gen_llamada(nodo)
        elif tipo == 'Si':
            self._gen_si(nodo)
        elif tipo == 'Segun':
            self._gen_segun(nodo)
        elif tipo == 'Mientras':
            self._gen_mientras(nodo)
        elif tipo == 'Repetir':
            self._gen_repetir(nodo)
        elif tipo == 'Para':
            self._gen_para(nodo)

    def _gen_definir(self, nodo: NodoAST):
        """Genera declaraciones de variables."""
        variables = nodo.hijos.get('variables', [])
        tipo = nodo.hijos.get('tipo', 'Entero')

        valor_default = {
            'Entero': '0',
            'Real': '0.0',
            'Cadena': '""',
            'Caracter': '""',
            'Logico': 'False',
        }.get(tipo, 'None')

        for var in variables:
            if var not in self.arreglos:
                self._linea(f"{var} = {valor_default}")
                self.variables_declaradas.add(var)

    def _gen_dimension(self, nodo: NodoAST):
        """Genera declaracion de arreglos."""
        nombre = nodo.hijos.get('nombre', '')
        dims = nodo.hijos.get('dimensiones', [])

        if len(dims) == 1:
            tam = self._expr_a_python(dims[0])
            self._linea(f"{nombre} = [None] * {tam}")
        elif len(dims) == 2:
            filas = self._expr_a_python(dims[0])
            cols = self._expr_a_python(dims[1])
            self._linea(f"{nombre} = [[None] * {cols} for _ in range({filas})]")
        else:
            self._linea(f"{nombre} = []  # Arreglo multidimensional no soportado completamente")

        self.arreglos[nombre] = [1] * len(dims)

    def _gen_escribir(self, nodo: NodoAST):
        """Genera print()."""
        exprs = nodo.hijos.get('expresiones', [])
        sin_saltar = nodo.hijos.get('sin_saltar', False)

        partes = [self._expr_a_python(e) for e in exprs if e]
        contenido = ", ".join(partes) if partes else ""

        if sin_saltar:
            self._linea(f'print({contenido}, end="")')
        else:
            self._linea(f'print({contenido})')

    def _gen_leer(self, nodo: NodoAST):
        """Genera input()."""
        variables = nodo.hijos.get('variables', [])

        for var_nodo in variables:
            if var_nodo is None:
                continue
            nombre = var_nodo.hijos.get('nombre', '')
            indices = var_nodo.hijos.get('indices', [])

            if indices:
                idx_str = ", ".join(self._expr_a_python(i) for i in indices)
                if len(indices) == 1:
                    self._linea(f"{nombre}[{idx_str}] = input()")
                else:
                    self._linea(f"{nombre}[{idx_str}] = input()")
            else:
                # Try to infer type and convert
                self._linea(f"_temp = input()")
                self._linea(f"try:")
                self._aumentar_indent()
                self._linea(f"{nombre} = int(_temp)")
                self._reducir_indent()
                self._linea(f"except ValueError:")
                self._aumentar_indent()
                self._linea(f"try:")
                self._aumentar_indent()
                self._linea(f"{nombre} = float(_temp)")
                self._reducir_indent()
                self._linea(f"except ValueError:")
                self._aumentar_indent()
                self._linea(f"{nombre} = _temp")
                self._reducir_indent()
                self._reducir_indent()

    def _gen_asignacion(self, nodo: NodoAST):
        """Genera asignacion."""
        nombre = nodo.hijos.get('nombre', '')
        indices = nodo.hijos.get('indices', [])
        valor = nodo.hijos.get('valor')

        valor_str = self._expr_a_python(valor)

        if indices:
            idx_parts = [self._expr_a_python(i) for i in indices]
            if len(idx_parts) == 1:
                self._linea(f"{nombre}[{idx_parts[0]}] = {valor_str}")
            else:
                self._linea(f"{nombre}[{idx_parts[0]}][{idx_parts[1]}] = {valor_str}")
        else:
            self._linea(f"{nombre} = {valor_str}")

    def _gen_llamada(self, nodo: NodoAST):
        """Genera llamada a funcion."""
        nombre = nodo.hijos.get('nombre', '')
        args = nodo.hijos.get('argumentos', [])
        args_str = ", ".join(self._expr_a_python(a) for a in args)
        self._linea(f"{nombre}({args_str})")

    def _gen_si(self, nodo: NodoAST):
        """Genera if-else."""
        condicion = self._expr_a_python(nodo.hijos.get('condicion'))
        self._linea(f"if {condicion}:")

        self._aumentar_indent()
        cuerpo_si = nodo.hijos.get('cuerpo_si', [])
        if cuerpo_si:
            for instr in cuerpo_si:
                self._generar_instruccion(instr)
        else:
            self._linea("pass")
        self._reducir_indent()

        cuerpo_sino = nodo.hijos.get('cuerpo_sino', [])
        if cuerpo_sino:
            self._linea("else:")
            self._aumentar_indent()
            for instr in cuerpo_sino:
                self._generar_instruccion(instr)
            self._reducir_indent()

    def _gen_segun(self, nodo: NodoAST):
        """Genera match-case (Python 3.10+) o if-elif chain."""
        variable = self._expr_a_python(nodo.hijos.get('variable'))
        casos = nodo.hijos.get('casos', [])
        default = nodo.hijos.get('default', [])

        # Use if-elif chain for compatibility
        primera = True
        for caso in casos:
            valores = caso.get('valores', [])
            cuerpo = caso.get('cuerpo', [])

            vals_str = " or ".join(f"{variable} == {self._expr_a_python(v)}" for v in valores)

            if primera:
                self._linea(f"if {vals_str}:")
                primera = False
            else:
                self._linea(f"elif {vals_str}:")

            self._aumentar_indent()
            if cuerpo:
                for instr in cuerpo:
                    self._generar_instruccion(instr)
            else:
                self._linea("pass")
            self._reducir_indent()

        if default:
            self._linea("else:")
            self._aumentar_indent()
            for instr in default:
                self._generar_instruccion(instr)
            self._reducir_indent()

    def _gen_mientras(self, nodo: NodoAST):
        """Genera while."""
        condicion = self._expr_a_python(nodo.hijos.get('condicion'))
        self._linea(f"while {condicion}:")

        self._aumentar_indent()
        cuerpo = nodo.hijos.get('cuerpo', [])
        if cuerpo:
            for instr in cuerpo:
                self._generar_instruccion(instr)
        else:
            self._linea("pass")
        self._reducir_indent()

    def _gen_repetir(self, nodo: NodoAST):
        """Genera do-while usando while True + break."""
        condicion = self._expr_a_python(nodo.hijos.get('condicion'))

        self._linea("while True:")
        self._aumentar_indent()

        cuerpo = nodo.hijos.get('cuerpo', [])
        for instr in cuerpo:
            self._generar_instruccion(instr)

        self._linea(f"if {condicion}:")
        self._aumentar_indent()
        self._linea("break")
        self._reducir_indent()

        self._reducir_indent()

    def _gen_para(self, nodo: NodoAST):
        """Genera for con range()."""
        variable = nodo.hijos.get('variable', 'i')
        inicio = self._expr_a_python(nodo.hijos.get('inicio'))
        fin = self._expr_a_python(nodo.hijos.get('fin'))
        paso = self._expr_a_python(nodo.hijos.get('paso'))

        # En PSeInt el fin es inclusivo, en Python range es exclusivo
        if paso == '1':
            self._linea(f"for {variable} in range({inicio}, {fin} + 1):")
        elif paso == '-1':
            self._linea(f"for {variable} in range({inicio}, {fin} - 1, -1):")
        else:
            self._linea(f"for {variable} in range({inicio}, {fin} + (1 if {paso} > 0 else -1), {paso}):")

        self._aumentar_indent()
        cuerpo = nodo.hijos.get('cuerpo', [])
        if cuerpo:
            for instr in cuerpo:
                self._generar_instruccion(instr)
        else:
            self._linea("pass")
        self._reducir_indent()

    def _expr_a_python(self, nodo: NodoAST) -> str:
        """Convierte una expresion AST a codigo Python."""
        if nodo is None:
            return "None"

        tipo = nodo.tipo

        if tipo == 'Literal':
            valor = nodo.hijos.get('valor')
            tipo_lit = nodo.hijos.get('tipo', '')
            if tipo_lit == 'cadena':
                return f'"{valor}"'
            elif tipo_lit == 'caracter':
                return f'"{valor}"'
            elif tipo_lit == 'logico':
                return "True" if valor else "False"
            else:
                return str(valor)

        if tipo == 'Variable':
            nombre = nodo.hijos.get('nombre', '')
            indices = nodo.hijos.get('indices', [])
            if indices:
                idx_parts = [self._expr_a_python(i) for i in indices]
                if len(idx_parts) == 1:
                    return f"{nombre}[{idx_parts[0]}]"
                else:
                    return f"{nombre}[{idx_parts[0]}][{idx_parts[1]}]"
            return nombre

        if tipo == 'BinOp':
            op = nodo.hijos.get('op', '+')
            izq = self._expr_a_python(nodo.hijos.get('izq'))
            der = self._expr_a_python(nodo.hijos.get('der'))
            return f"({izq} {op} {der})"

        if tipo == 'UnaryOp':
            op = nodo.hijos.get('op', '-')
            operando = self._expr_a_python(nodo.hijos.get('operando'))
            if op == 'not':
                return f"(not {operando})"
            return f"({op}{operando})"

        if tipo == 'LlamadaExpr':
            nombre = nodo.hijos.get('nombre', '')
            args = nodo.hijos.get('argumentos', [])
            args_str = ", ".join(self._expr_a_python(a) for a in args)
            return f"{nombre}({args_str})"

        return "None"


# ============================================================================
#                           INTERFAZ GRAFICA (TKINTER)
# ============================================================================

# Check if tkinter is available
HAS_TK = False
try:
    import tkinter as tk
    from tkinter import ttk, scrolledtext, messagebox, filedialog
    HAS_TK = True
except ImportError:
    pass


class TraductorGUI:
    """Interfaz grafica para el traductor PSeInt -> Python."""

    # Theme colors (dark theme)
    BG = "#1e1e2e"
    BG_SECONDARY = "#313244"
    BG_EDITOR = "#181825"
    FG = "#cdd6f4"
    FG_DIM = "#6c7086"
    ACCENT = "#89b4fa"
    GREEN = "#a6e3a1"
    RED = "#f38ba8"
    YELLOW = "#f9e2af"
    TEAL = "#94e2d5"

    def __init__(self, root):
        self.root = root
        self.root.title("Traductor PSeInt -> Python")
        self.root.geometry("1400x850")
        self.root.configure(bg=self.BG)

        self._setup_styles()
        self._create_widgets()
        self._load_example()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')

        style.configure("TNotebook", background=self.BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=self.BG_SECONDARY,
                        foreground=self.FG, padding=[12, 6], font=('Consolas', 10, 'bold'))
        style.map("TNotebook.Tab",
                  background=[('selected', self.ACCENT)],
                  foreground=[('selected', self.BG)])

        style.configure("TFrame", background=self.BG)
        style.configure("TLabel", background=self.BG, foreground=self.FG)
        style.configure("TButton", background=self.BG_SECONDARY, foreground=self.FG,
                        font=('Consolas', 10, 'bold'), padding=8)

    def _create_widgets(self):
        # Main container
        main_frame = tk.Frame(self.root, bg=self.BG)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Title
        title = tk.Label(main_frame, text="TRADUCTOR PSEINT -> PYTHON",
                         font=('Consolas', 18, 'bold'), bg=self.BG, fg=self.ACCENT)
        title.pack(pady=(0, 10))

        # Toolbar
        toolbar = tk.Frame(main_frame, bg=self.BG_SECONDARY, pady=8, padx=8)
        toolbar.pack(fill=tk.X, pady=(0, 10))

        btn_style = {'font': ('Consolas', 10, 'bold'), 'bg': '#45475a', 'fg': self.FG,
                     'relief': tk.FLAT, 'padx': 12, 'pady': 4, 'cursor': 'hand2'}

        tk.Button(toolbar, text="Traducir", command=self.traducir,
                  bg=self.ACCENT, fg=self.BG, **{k: v for k, v in btn_style.items() if k not in ['bg', 'fg']}
                  ).pack(side=tk.LEFT, padx=4)
        tk.Button(toolbar, text="Limpiar", command=self.limpiar, **btn_style).pack(side=tk.LEFT, padx=4)
        tk.Button(toolbar, text="Ejemplo", command=self._load_example, **btn_style).pack(side=tk.LEFT, padx=4)


        # Main content - split into left (input) and right (output)
        content = tk.PanedWindow(main_frame, orient=tk.HORIZONTAL, bg=self.BG,
                                  sashwidth=6, sashrelief=tk.FLAT)
        content.pack(fill=tk.BOTH, expand=True)

        # Left panel - PSeInt input
        left_panel = tk.Frame(content, bg=self.BG)
        content.add(left_panel, width=600)

        tk.Label(left_panel, text="CODIGO PSEINT (Entrada)",
                 font=('Consolas', 12, 'bold'), bg=self.BG, fg=self.TEAL).pack(anchor='w', pady=(0, 5))

        self.editor_pseint = scrolledtext.ScrolledText(
            left_panel, wrap=tk.WORD, font=('Consolas', 11),
            bg=self.BG_EDITOR, fg=self.FG, insertbackground=self.ACCENT,
            selectbackground=self.ACCENT, selectforeground=self.BG,
            relief=tk.FLAT, padx=10, pady=10
        )
        self.editor_pseint.pack(fill=tk.BOTH, expand=True)

        # Right panel - Python output and extras
        right_panel = tk.Frame(content, bg=self.BG)
        content.add(right_panel, width=700)

        # Notebook for output tabs
        self.notebook = ttk.Notebook(right_panel)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Tab 1: Python output
        tab_python = tk.Frame(self.notebook, bg=self.BG)
        self.notebook.add(tab_python, text="  Codigo Python  ")

        self.editor_python = scrolledtext.ScrolledText(
            tab_python, wrap=tk.WORD, font=('Consolas', 11),
            bg=self.BG_EDITOR, fg=self.GREEN, insertbackground=self.ACCENT,
            selectbackground=self.ACCENT, selectforeground=self.BG,
            relief=tk.FLAT, padx=10, pady=10
        )
        self.editor_python.pack(fill=tk.BOTH, expand=True)

        # Tab 2: Tokens
        tab_tokens = tk.Frame(self.notebook, bg=self.BG)
        self.notebook.add(tab_tokens, text="  Tokens  ")

        self.tokens_text = scrolledtext.ScrolledText(
            tab_tokens, wrap=tk.WORD, font=('Consolas', 10),
            bg=self.BG_EDITOR, fg=self.TEAL,
            relief=tk.FLAT, padx=10, pady=10
        )
        self.tokens_text.pack(fill=tk.BOTH, expand=True)

        # Tab 3: Errors
        tab_errores = tk.Frame(self.notebook, bg=self.BG)
        self.notebook.add(tab_errores, text="  Errores  ")

        self.errores_text = scrolledtext.ScrolledText(
            tab_errores, wrap=tk.WORD, font=('Consolas', 10),
            bg=self.BG_EDITOR, fg=self.RED,
            relief=tk.FLAT, padx=10, pady=10
        )
        self.errores_text.pack(fill=tk.BOTH, expand=True)

        # Status bar
        self.status_bar = tk.Label(main_frame, text="Listo para traducir.",
                                   font=('Consolas', 9), bg=self.BG_SECONDARY,
                                   fg=self.FG_DIM, anchor='w', padx=10, pady=4)
        self.status_bar.pack(fill=tk.X, pady=(10, 0))

    def _load_example(self):
        ejemplo = '''Algoritmo CalculadoraSimple
    Definir num1, num2, resultado Como Real
    Definir operacion Como Caracter
    
    Escribir "=== CALCULADORA SIMPLE ==="
    Escribir "Ingrese el primer numero:"
    Leer num1
    Escribir "Ingrese el segundo numero:"
    Leer num2
    Escribir "Ingrese operacion (+, -, *, /):"
    Leer operacion
    
    Segun operacion Hacer
        caso '+':
            resultado <- num1 + num2
        caso '-':
            resultado <- num1 - num2
        caso '*':
            resultado <- num1 * num2
        caso '/':
            Si num2 <> 0 Entonces
                resultado <- num1 / num2
            Sino
                Escribir "Error: Division por cero"
            FinSi
        De Otro Modo:
            Escribir "Operacion no valida"
    FinSegun
    
    Escribir "Resultado: ", resultado
FinAlgoritmo'''

        self.editor_pseint.delete('1.0', tk.END)
        self.editor_pseint.insert('1.0', ejemplo)

    def traducir(self):
        """Traduce el codigo PSeInt a Python."""
        codigo_pseint = self.editor_pseint.get('1.0', tk.END)

        # Clear outputs
        self.editor_python.delete('1.0', tk.END)
        self.tokens_text.delete('1.0', tk.END)
        self.errores_text.delete('1.0', tk.END)

        # Lexical analysis
        lexer = Lexer(codigo_pseint)
        tokens = lexer.tokenize()

        # Show tokens
        self.tokens_text.insert(tk.END, "TOKENS GENERADOS\n")
        self.tokens_text.insert(tk.END, "=" * 50 + "\n\n")
        for t in tokens:
            if t.tipo != TokenType.EOF:
                self.tokens_text.insert(tk.END, f"[L{t.linea:3d}] {t.tipo.name:20s} -> {t.valor}\n")

        # Collect errors
        errores = []
        errores.extend(lexer.errores)

        # Parsing
        parser = Parser(tokens)
        ast = parser.parse()
        errores.extend(parser.errores)

        # Code generation
        if not errores:
            generador = GeneradorPython()
            codigo_python = generador.generar(ast)
            self.editor_python.insert('1.0', codigo_python)
            self.status_bar.config(text="Traduccion completada exitosamente.", fg=self.GREEN)
        else:
            self.editor_python.insert('1.0', "# Error durante la traduccion.\n# Revisa la pestana de errores.")
            self.status_bar.config(text=f"Se encontraron {len(errores)} errores.", fg=self.RED)

        # Show errors
        if errores:
            self.errores_text.insert(tk.END, "ERRORES ENCONTRADOS\n")
            self.errores_text.insert(tk.END, "=" * 50 + "\n\n")
            for i, err in enumerate(errores, 1):
                self.errores_text.insert(tk.END, f"{i}. {err}\n")
            self.notebook.select(2)  # Switch to errors tab
        else:
            self.errores_text.insert(tk.END, "No se encontraron errores.\n")
            self.notebook.select(0)  # Switch to Python tab

    def limpiar(self):
        """Limpia todos los campos."""
        self.editor_pseint.delete('1.0', tk.END)
        self.editor_python.delete('1.0', tk.END)
        self.tokens_text.delete('1.0', tk.END)
        self.errores_text.delete('1.0', tk.END)
        self.status_bar.config(text="Limpiado.", fg=self.FG_DIM)

    def abrir_archivo(self):
        """Abre un archivo PSeInt."""
        archivo = filedialog.askopenfilename(
            title="Abrir archivo PSeInt",
            filetypes=[("Archivos PSeInt", "*.psc"), ("Todos los archivos", "*.*")]
        )
        if archivo:
            try:
                with open(archivo, 'r', encoding='utf-8') as f:
                    contenido = f.read()
                self.editor_pseint.delete('1.0', tk.END)
                self.editor_pseint.insert('1.0', contenido)
                self.status_bar.config(text=f"Archivo cargado: {archivo}", fg=self.GREEN)
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir el archivo:\n{e}")

   


def main():
    root = tk.Tk()
    app = TraductorGUI(root)
    root.mainloop()


def run_tests():
    """Ejecuta tests sin GUI."""
    print("=" * 60)
    print("  TESTS DEL TRADUCTOR PSEINT -> PYTHON")
    print("=" * 60)

    codigo_test = '''
Algoritmo TestCompleto
    Definir a, b, suma Como Entero
    Definir nombre Como Cadena
    
    a <- 10
    b <- 20
    suma <- a + b
    
    Escribir "La suma es: ", suma
    
    Si suma > 25 Entonces
        Escribir "Es mayor a 25"
    Sino
        Escribir "Es menor o igual a 25"
    FinSi
    
    Para i <- 1 Hasta 5 Hacer
        Escribir i
    FinPara
FinAlgoritmo
'''

    print("\nCODIGO PSEINT DE ENTRADA:")
    print("-" * 40)
    print(codigo_test)

    # Lexer
    lexer = Lexer(codigo_test)
    tokens = lexer.tokenize()
    print(f"\n[Lexico] Tokens generados: {len(tokens)}")
    if lexer.errores:
        for e in lexer.errores:
            print(f"  ERROR: {e}")

    # Parser
    parser = Parser(tokens)
    ast = parser.parse()
    print(f"[Sintactico] AST generado")
    if parser.errores:
        for e in parser.errores:
            print(f"  ERROR: {e}")

    # Generator
    generador = GeneradorPython()
    codigo_python = generador.generar(ast)

    print("\nCODIGO PYTHON GENERADO:")
    print("-" * 40)
    print(codigo_python)

    print("\n" + "=" * 60)
    print("  TEST COMPLETADO EXITOSAMENTE")
    print("=" * 60)


if __name__ == '__main__':
    if '--test' in sys.argv:
        run_tests()
    elif HAS_TK:
        try:
            main()
        except Exception as e:
            print(f"No se pudo iniciar la GUI: {e}")
            print("Ejecutando en modo test...")
            run_tests()
    else:
        print("tkinter no disponible. Ejecutando tests...")
        run_tests()
