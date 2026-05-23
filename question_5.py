import re
import os

C_KEYWORDS = [
    "auto", "break", "case", "char", "const", "continue", "default", "do",
    "double", "else", "enum", "extern", "float", "for", "goto", "if",
    "int", "long", "register", "return", "short", "signed", "sizeof", "static",
    "struct", "switch", "typedef", "union", "unsigned", "void", "volatile",
    "while", "print", "true", "false"
]

LEX_MAP = {
    '(': 'L_PAREN',  ')': 'R_PAREN',  '{': 'L_BRACE',   '}': 'R_BRACE',
    ';': 'SEMICOLON','=': 'ASSIGN',   '+=': 'ADD_ASSIGN','-=': 'SUB_ASSIGN',
    '*=': 'MUL_ASSIGN','/=': 'DIV_ASSIGN',
    '<': 'LT', '>': 'GT', '==': 'EQ', '||': 'OR', '&&': 'AND',
    '!=': 'NE', '<=': 'LE', '>=': 'GE',
    '+': 'PLUS', '-': 'MINUS', '*': 'MULT', '/': 'DIV',
    '%': 'MOD',  '!': 'NOT',  '++': 'INC',  '--': 'DEC'
}

def display_lexical_specification():
    print("\n" + "="*70)
    print("  LEXICAL SPECIFICATION — Token Categories & Regular Expressions")
    print("="*70)
    spec = [
        ("KEYWORD",     "int|float|if|else|while|print|true|false|...",
         "Reserved words of the language"),
        ("INT_LITERAL",  r"\d+",
         "Sequence of one or more decimal digits"),
        ("FLOAT_LITERAL",r"\d+\.\d+",
         "Digits, a dot, followed by more digits"),
        ("IDENTIFIER",   r"[a-zA-Z_][a-zA-Z0-9_]*",
         "Letter/underscore then letters/digits/underscores"),
        ("ASSIGN",       r"=",            "Simple assignment"),
        ("ADD_ASSIGN",   r"\+=",          "Addition-assignment compound"),
        ("SUB_ASSIGN",   r"-=",           "Subtraction-assignment compound"),
        ("MUL_ASSIGN",   r"\*=",          "Multiplication-assignment compound"),
        ("DIV_ASSIGN",   r"/=",           "Division-assignment compound"),
        ("PLUS",         r"\+",           "Addition operator"),
        ("MINUS",        r"-",            "Subtraction operator"),
        ("MULT",         r"\*",           "Multiplication operator"),
        ("DIV",          r"/",            "Division operator"),
        ("MOD",          r"%",            "Modulo operator"),
        ("EQ",           r"==",           "Equality relational operator"),
        ("NE",           r"!=",           "Not-equal relational operator"),
        ("LT",           r"<",            "Less-than relational operator"),
        ("GT",           r">",            "Greater-than relational operator"),
        ("LE",           r"<=",           "Less-or-equal relational operator"),
        ("GE",           r">=",           "Greater-or-equal relational operator"),
        ("AND",          r"&&",           "Logical AND boolean operator"),
        ("OR",           r"\|\|",         "Logical OR boolean operator"),
        ("NOT",          r"!",            "Logical NOT unary operator"),
        ("INC",          r"\+\+",         "Increment operator"),
        ("DEC",          r"--",           "Decrement operator"),
        ("L_PAREN",      r"\(",           "Left parenthesis"),
        ("R_PAREN",      r"\)",           "Right parenthesis"),
        ("L_BRACE",      r"\{",           "Left brace (block open)"),
        ("R_BRACE",      r"\}",           "Right brace (block close)"),
        ("SEMICOLON",    r";",            "Statement terminator"),
        ("COMMENT_SL",   r"//.*",         "Single-line comment (stripped)"),
        ("COMMENT_ML",   r"/\*.*?\*/",    "Multi-line comment (stripped)"),
        ("BAD_NUMBER",   r"\d+(\.\d+){2,}","Malformed numeric literal (error)"),
        ("BAD_ID",       r"\d+[a-zA-Z_]+","Digit-led identifier (error)"),
    ]
    print(f"  {'Token Class':<16} {'Regular Expression':<32} Description")
    print("  " + "-"*68)
    for name, regex, desc in spec:
        print(f"  {name:<16} {regex:<32} {desc}")
    print("="*70)

RE_SYMBOLS    = r'\+\+|--|\+=|-=|\*=|/=|==|!=|<=|>=|&&|\|\||[=+\-*/%;,()\[\]{}<>!]'
RE_BAD_NUMBER = r'\d+(\.\d+){2,}'
RE_BAD_ID     = r'\d+[a-zA-Z_]+'
RE_NUMBER     = r'\d+\.\d+|\d+'
RE_IDENTIFIER = r'[a-zA-Z_]\w*'

AUG_ASSIGN  = ["+=", "-=", "*=", "/=", "%=", "&=", "|=", "^="]
MATH_OPS    = ["+", "-", "*", "/", "%"]
COMP_OPS    = ["==", "!=", "<", ">", "<=", ">="]
BOOL_OPS    = ["&&", "||"]
ALL_OPS     = MATH_OPS + COMP_OPS + BOOL_OPS
UNARY_OPS   = ["!"]

EXPR_STOP_KEYWORDS = {"int", "float", "if", "while", "else", "return",
                      "for", "do", "struct", "typedef", "enum", "extern"}

STMT_STARTERS = {"int", "float", "if", "while", "else", "print", "{", "}"}

TERMINALS     = ["int", "float", "id", ";", "=", "num", "(", ")", "{", "}", "OP", "ASSIGN_OP", "CONTROL", "$"]
NON_TERMINALS = ["S", "Decl", "Assign", "E", "E_Prime", "ControlStmt", "Block", "Init", "ElseClause", "PrintStmt"]

FIRST = {
    "S":           {"int", "float", "id", "CONTROL", "print"},
    "Decl":        {"int", "float"},
    "Assign":      {"id"},
    "ControlStmt": {"CONTROL"},
    "PrintStmt":   {"print"},
    "E":           {"id", "num", "(", "!"},
    "E_Prime":     {"OP", "epsilon"},
    "Block":       {"{"},
    "ElseClause":  {"else", "epsilon"},
}
FOLLOW = {
    "S":           {"$", "}"},
    "Decl":        {"$", "id", "int", "float", "CONTROL", "print", "}"},
    "Assign":      {"$", "id", "int", "float", "CONTROL", "print", "}"},
    "E":           {";", ")", "{"},
    "E_Prime":     {";", ")", "{"},
    "ControlStmt": {"$", "id", "int", "float", "CONTROL", "print", "}"},
    "PrintStmt":   {"$", "id", "int", "float", "CONTROL", "print", "}"},
    "ElseClause":  {"$", "id", "int", "float", "CONTROL", "print", "}"},
}

token_stream   = []
lexical_errors = []

class SymbolTable:
    def __init__(self):
        self.scopes         = [{}]
        self.current_offset = 0
        self.scope_level    = 0
        self.all_entries    = []

    def enter_scope(self):
        self.scope_level += 1
        self.scopes.append({})
        print(f"\n{'  ' * self.scope_level}>>> Entering Scope Level {self.scope_level} <<<")

    def exit_scope(self):
        if len(self.scopes) > 1:
            exited = self.scopes.pop()
            names  = list(exited.keys()) if exited else ['none']
            print(f"{'  ' * self.scope_level}<<< Exiting Scope Level {self.scope_level} "
                  f"(released: {names}) >>>")
            self.scope_level -= 1

    def insert(self, name, var_type, line):
        if name in self.scopes[-1]:
            return False, (f"SEMANTIC ERROR (Line {line}): "
                           f"Multiple declarations of '{name}' in same scope")
        offset = self.current_offset
        entry  = {'name': name, 'type': var_type,
                  'scope': self.scope_level, 'offset': offset, 'line': line}
        self.scopes[-1][name]  = entry
        self.current_offset   += 4
        self.all_entries.append(entry)
        indent = '  ' * (self.scope_level + 1)
        print(f"{indent}[INSERT] Name: {name:10s} | Type: {var_type:6s} | "
              f"Scope: {self.scope_level} | Offset: {offset} | Line: {line}")
        return True, None

    def lookup(self, name):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None

    def dump(self):
        print("\n" + "="*65)
        print("  SYMBOL TABLE — FINAL DUMP")
        print("="*65)
        print(f"  {'Name':<12} {'Type':<8} {'Scope':<7} {'Offset':<8} {'Line'}")
        print("  " + "-"*55)
        if not self.all_entries:
            print("  (empty)")
        for e in self.all_entries:
            print(f"  {e['name']:<12} {e['type']:<8} {e['scope']:<7} {e['offset']:<8} {e['line']}")
        print("="*65)


class SemanticAnalyzer:
    def __init__(self, symbol_table):
        self.st           = symbol_table
        self.errors       = []
        self.pre_declared = set()

    def pre_declare(self, tokens):
        i = 0
        while i < len(tokens):
            t = tokens[i]
            if t['value'] in ['int', 'float']:
                if i + 1 < len(tokens) and tokens[i+1]['kind'] == 'ID':
                    self.pre_declared.add(tokens[i+1]['value'])
            i += 1

    def analyze(self, tokens):
        self.pre_declare(tokens)
        print("\n--- SYMBOL TABLE & SEMANTIC ANALYSIS ---")
        print("  (Scope 0 = global)\n")
        i = 0
        while i < len(tokens):
            t = tokens[i]
            if t['value'] == '{':
                self.st.enter_scope()
            elif t['value'] == '}':
                self.st.exit_scope()
            elif t['value'] in ['int', 'float']:
                v_type = t['value']
                if i + 1 < len(tokens) and tokens[i+1]['kind'] == 'ID':
                    v_name = tokens[i+1]['value']
                    ok, err = self.st.insert(v_name, v_type, t['line'])
                    if not ok:
                        self.errors.append(err)
                    if i + 2 < len(tokens) and tokens[i+2]['value'] == '=':
                        if i + 3 < len(tokens) and tokens[i+3]['kind'] == 'VALUE':
                            val = tokens[i+3]['value']
                            if v_type == 'int' and '.' in val:
                                self.errors.append(
                                    f"SEMANTIC ERROR (Line {t['line']}): Type mismatch — "
                                    f"assigning float literal to int '{v_name}'"
                                )
                        if i + 3 < len(tokens) and tokens[i+3]['kind'] == 'KEYWORD' \
                                and tokens[i+3]['value'] in ('true', 'false'):
                            self.errors.append(
                                f"SEMANTIC ERROR (Line {t['line']}): Type mismatch — "
                                f"assigning boolean literal '{tokens[i+3]['value']}' "
                                f"to {v_type} variable '{v_name}'"
                            )
            elif t['kind'] == 'ID':
                is_after_type = (i > 0 and tokens[i-1]['value'] in ['int', 'float'])
                if not is_after_type:
                    found = self.st.lookup(t['value'])
                    if not found and t['value'] not in self.pre_declared:
                        self.errors.append(
                            f"SEMANTIC ERROR (Line {t['line']}): "
                            f"Undeclared variable '{t['value']}'"
                        )
                    elif found:
                        indent = '  ' * (self.st.scope_level + 1)
                        print(f"{indent}[LOOKUP] '{t['value']}' — "
                              f"Type: {found['type']}, Scope: {found['scope']}, "
                              f"Offset: {found['offset']}")

                        if (i + 1 < len(tokens) and tokens[i+1]['value'] == '=' and
                                i + 2 < len(tokens) and tokens[i+2]['kind'] == 'VALUE'):
                            rhs_val = tokens[i+2]['value']
                            if found['type'] == 'int' and '.' in rhs_val:
                                self.errors.append(
                                    f"SEMANTIC ERROR (Line {t['line']}): Type mismatch — "
                                    f"assigning float literal '{rhs_val}' to int variable '{t['value']}'"
                                )
                        if (i + 1 < len(tokens) and tokens[i+1]['value'] == '=' and
                                i + 2 < len(tokens) and tokens[i+2]['kind'] == 'KEYWORD'
                                and tokens[i+2]['value'] in ('true', 'false')):
                            self.errors.append(
                                f"SEMANTIC ERROR (Line {t['line']}): Type mismatch — "
                                f"assigning boolean literal '{tokens[i+2]['value']}' "
                                f"to {found['type']} variable '{t['value']}'"
                            )
            elif t['value'] in ['if', 'while']:
                if i + 2 < len(tokens) and tokens[i+2]['value'] == '=':
                    self.errors.append(
                        f"SEMANTIC ERROR (Line {t['line']}): "
                        f"Assignment '=' used as boolean condition in '{t['value']}'"
                    )
            i += 1
        self.st.dump()
        return self.errors


def strip_comments(text):
    return re.sub(r'//.*|/\*.*?\*/', '', text, flags=re.DOTALL)

def idToken(line_content, line_num):
    combined_pattern = (
        f"(?P<BAD_NUM>{RE_BAD_NUMBER})|"
        f"(?P<BAD_ID>{RE_BAD_ID})|"
        f"(?P<ID>{RE_IDENTIFIER})|"
        f"(?P<NUM>{RE_NUMBER})|"
        f"(?P<SYM>{RE_SYMBOLS})"
    )
    last_end = 0
    print(f"Line {line_num}: ", end="")
    for match in re.finditer(combined_pattern, line_content):
        gap = line_content[last_end:match.start()].strip()
        if gap:
            lexical_errors.append(f"LEXICAL ERROR (Line {line_num}): Illegal char '{gap}'")
        kind, token = match.lastgroup, match.group()
        if kind == "BAD_NUM":
            lexical_errors.append(f"LEXICAL ERROR (Line {line_num}): Malformed number '{token}'")
            token_stream.append({'kind': 'VALUE',  'value': token, 'line': line_num})
        elif kind == "BAD_ID":
            lexical_errors.append(f"LEXICAL ERROR (Line {line_num}): Invalid ID '{token}'")
            token_stream.append({'kind': 'VALUE',  'value': token, 'line': line_num})
        elif kind == "ID":
            label = "KEYWORD" if token in C_KEYWORDS else "ID"
            print(f"<{label}, {token}>", end=" ")
            token_stream.append({'kind': label, 'value': token, 'line': line_num})
        elif kind == "NUM":
            print(f"<VALUE, {token}>", end=" ")
            token_stream.append({'kind': 'VALUE', 'value': token, 'line': line_num})
        elif kind == "SYM":
            name = LEX_MAP.get(token, "SYMBOL")
            print(f"<{name}, {token}>", end=" ")
            token_stream.append({'kind': name, 'value': token, 'line': line_num})
        last_end = match.end()
    print()

def check_missing_semicolons(tokens):
    errors = []
    lines = {}
    for t in tokens:
        lines.setdefault(t['line'], []).append(t)
    for ln in sorted(lines.keys()):
        toks = lines[ln]
        last = toks[-1]
        if last['value'] not in (';', '{', '}', '('):
            has_semi   = any(t['value'] == ';' for t in toks)
            has_assign = any(t['value'] in ['='] + AUG_ASSIGN for t in toks)
            is_ctrl    = any(t['value'] in ('if', 'while', 'else') for t in toks)
            if not has_semi and has_assign and not is_ctrl:
                err = f"SYNTAX ERROR (Line {ln}): Missing semicolon at end of statement"
                if err not in errors:
                    errors.append(err)
    return errors

def check_missing_bool_ops(tokens):
    errors = []
    i = 0
    while i < len(tokens):
        if tokens[i]['value'] in ('while', 'if'):
            ctrl_line = tokens[i]['line']
            i += 1
            if i < len(tokens) and tokens[i]['value'] == '(':
                i += 1
                depth = 1
                prev_was_operand = False
                while i < len(tokens) and depth > 0:
                    t = tokens[i]
                    if t['value'] == '(':
                        depth += 1; prev_was_operand = False
                    elif t['value'] == ')':
                        depth -= 1
                    elif t['value'] in ALL_OPS or t['value'] in UNARY_OPS:
                        prev_was_operand = False
                    elif t['kind'] in ('ID', 'VALUE'):
                        if prev_was_operand:
                            err = (f"SYNTAX ERROR (Line {ctrl_line}): "
                                   f"Missing boolean operator in condition "
                                   f"(possibly before '{t['value']}')")
                            if err not in errors:
                                errors.append(err)
                        prev_was_operand = True
                    i += 1
                continue
        i += 1
    return errors

class Node:
    def __init__(self, name):
        self.name     = name
        self.children = []

    def add(self, name_or_node):
        if isinstance(name_or_node, Node):
            self.children.append(name_or_node)
            return name_or_node
        n = Node(str(name_or_node))
        self.children.append(n)
        return n

    def display(self, prefix=""):
        for i, child in enumerate(self.children):
            is_last   = (i == len(self.children) - 1)
            connector = "└── " if is_last else "├── "
            print(prefix + connector + child.name)
            child.display(prefix + ("    " if is_last else "│   "))

class SyntaxAnalyzer:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos    = 0
        self.lmd    = []
        self.errors = []

    def current(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def peek(self, offset=1):
        idx = self.pos + offset
        return self.tokens[idx] if idx < len(self.tokens) else None

    def advance(self):
        t = self.tokens[self.pos]
        self.pos += 1
        return t

    def match_val(self, parent, val):
        t = self.current()
        if t and t['value'] == val:
            parent.add(f"'{t['value']}'")
            return self.advance()
        line = t['line'] if t else '?'
        got  = t['value'] if t else 'EOF'
        msg  = f"SYNTAX ERROR (Line {line}): Expected '{val}', got '{got}'"
        if msg not in self.errors:
            self.errors.append(msg)
        return None

    def require_semicolon(self, parent):
        t = self.current()
        if t and t['value'] == ';':
            parent.add("';'")
            self.advance()
        else:
            line = t['line'] if t else '?'
            msg  = f"SYNTAX ERROR (Line {line}): Missing semicolon at end of statement"
            if msg not in self.errors:
                self.errors.append(msg)

    def skip_to_recovery(self, line_num):
        while self.pos < len(self.tokens):
            t = self.current()
            if t['value'] == ';':
                self.advance(); return
            if t['value'] in ('}', '{'):
                return
            if t['line'] > line_num and t['value'] in STMT_STARTERS:
                return
            self.advance()

    def parse(self):
        root = Node("Program")
        while self.pos < len(self.tokens):
            t = self.current()
            if not t: break
            if t['value'] == '}':
                self.advance(); continue
            try:
                stmt = Node("Stmt")
                self.parse_stmt(stmt)
                root.children.append(stmt)
            except Exception:
                err_line = t['line']
                self.lmd.append(f"!! [SYNTAX ERROR at Line {err_line}: Skipping] !!")
                self.skip_to_recovery(err_line)
        return root

    def parse_stmt(self, parent):
        t = self.current()
        if not t: return
        v, k = t['value'], t['kind']

        if v in ('int', 'float'):
            self.lmd.append("Stmt -> Decl")
            self.parse_decl(parent.add("Decl"))

        elif v == 'if':
            self.lmd.append("Stmt -> IfStmt")
            self.parse_if(parent.add("IfStmt"))

        elif v == 'while':
            self.lmd.append("Stmt -> WhileStmt")
            self.parse_while(parent.add("WhileStmt"))

        elif v == 'print':
            self.lmd.append("Stmt -> PrintStmt")
            self.parse_print(parent.add("PrintStmt"))

        elif v == '{':
            self.lmd.append("Stmt -> Block")
            self.parse_block(parent.add("Block"))

        elif k in ('ID', 'KEYWORD') and v not in STMT_STARTERS:
            nxt = self.peek()
            if nxt and nxt['value'] in (['='] + AUG_ASSIGN):
                self.lmd.append("Stmt -> Assign")
                self.parse_assign(parent.add("Assign"))
            else:
                msg = f"SYNTAX ERROR (Line {t['line']}): Unexpected token '{v}'"
                if msg not in self.errors:
                    self.errors.append(msg)
                self.advance()

        elif k == 'VALUE':
            msg = f"SYNTAX ERROR (Line {t['line']}): L-value required"
            if msg not in self.errors:
                self.errors.append(msg)
            self.skip_to_recovery(t['line'])

        else:
            if v not in (';', '}', ')'):
                msg = f"SYNTAX ERROR (Line {t['line']}): Unexpected token '{v}'"
                if msg not in self.errors:
                    self.errors.append(msg)
            self.advance()

    def parse_decl(self, parent):
        t = self.advance()
        parent.add(f"'{t['value']}'")
        id_tok = self.current()
        if id_tok and id_tok['kind'] == 'ID':
            parent.add(f"'{id_tok['value']}'")
            self.advance()
        else:
            msg = f"SYNTAX ERROR (Line {t['line']}): Expected identifier after '{t['value']}'"
            if msg not in self.errors: self.errors.append(msg)

        if self.current() and self.current()['value'] == '=':
            parent.add("'='"); self.advance()
            self.parse_expr(parent)

        self.require_semicolon(parent)

    def parse_assign(self, parent):
        id_tok = self.advance()
        parent.add(f"'{id_tok['value']}'")
        op = self.current()
        if op and op['value'] in (['='] + AUG_ASSIGN):
            parent.add(f"'{op['value']}'"); self.advance()
            self.parse_expr(parent)
        else:
            got = op['value'] if op else 'EOF'
            msg = f"SYNTAX ERROR (Line {id_tok['line']}): Expected assignment operator, got '{got}'"
            if msg not in self.errors: self.errors.append(msg)
        self.require_semicolon(parent)

    def parse_expr(self, parent):

        expr_node = parent.add("Expr")
        while self.pos < len(self.tokens):
            t = self.current()
            if not t: break
            v, k = t['value'], t['kind']

            if v in (';', '}'):
                break
            if v == ')':
                break
            if k == 'KEYWORD' and v in EXPR_STOP_KEYWORDS:
                break

            nxt = self.peek()
            if k == 'ID' and nxt and nxt['value'] == '(':
                msg = (f"SYNTAX ERROR (Line {t['line']}): "
                       f"Invalid function call '{v}(...)' — "
                       f"user-defined functions are not supported")
                if msg not in self.errors:
                    self.errors.append(msg)
                expr_node.add(f"'{v}'"); self.advance()  
                self.advance()  
                depth = 1
                while self.pos < len(self.tokens) and depth > 0:
                    inner = self.current()['value']
                    if inner == '(': depth += 1
                    elif inner == ')': depth -= 1
                    self.advance()
                expr_node.add("'INVALID_CALL'")
                break

            if v == '(':
                open_line = t['line']
                expr_node.add("'('"); self.advance()
                self.parse_expr(expr_node)
                if self.current() and self.current()['value'] == ')':
                    expr_node.add("')'"); self.advance()
                else:
                    msg = f"SYNTAX ERROR (Line {open_line}): Missing closing ')' in expression"
                    if msg not in self.errors:
                        self.errors.append(msg)
                    expr_node.add("'MISSING_CLOSE_PAREN'")
                    break
            else:
                expr_node.add(f"'{v}'"); self.advance()

    def parse_condition(self, parent):
        opening = self.current()
        open_line = opening['line'] if opening else '?'
        if not self.match_val(parent, '('):
            return  

        cond = parent.add("Condition")
        depth = 1
        while self.pos < len(self.tokens) and depth > 0:
            t = self.current()
            v = t['value']
            if v == '{':
                msg = (f"SYNTAX ERROR (Line {open_line}): "
                       f"Missing closing ')' for condition")
                if msg not in self.errors:
                    self.errors.append(msg)
                cond.add("'MISSING_CLOSE_PAREN'")
                return  
            if v == '(':
                depth += 1; cond.add(f"'{v}'"); self.advance()
            elif v == ')':
                depth -= 1
                if depth == 0: break
                cond.add(f"'{v}'"); self.advance()
            else:
                cond.add(f"'{v}'"); self.advance()
        self.match_val(parent, ')')

    def parse_if(self, parent):
        self.advance(); parent.add("'if'")
        self.parse_condition(parent)
        self.parse_body(parent)
        t = self.current()
        if t and t['value'] == 'else':
            self.advance()
            else_node = parent.add("ElseClause")
            else_node.add("'else'")
            nxt = self.current()
            if nxt and nxt['value'] == 'if':
                self.lmd.append("ElseClause -> else IfStmt")
                self.parse_if(else_node.add("IfStmt"))
            else:
                self.lmd.append("ElseClause -> else Body")
                self.parse_body(else_node)
        else:
            self.lmd.append("IfStmt -> if ( Cond ) Body")

    def parse_while(self, parent):
        self.advance(); parent.add("'while'")
        self.parse_condition(parent)
        self.parse_body(parent)
        self.lmd.append("WhileStmt -> while ( Cond ) Body")

    def parse_body(self, parent):
        t = self.current()
        if t and t['value'] == '{':
            self.parse_block(parent.add("Block"))
        elif t:
            self.parse_stmt(parent.add("Stmt"))

    def parse_block(self, parent):
        self.match_val(parent, '{')
        while self.pos < len(self.tokens):
            t = self.current()
            if not t or t['value'] == '}': break
            stmt = parent.add("Stmt")
            try:
                self.parse_stmt(stmt)
            except Exception:
                err_line = t['line']
                self.lmd.append(f"!! [SYNTAX ERROR at Line {err_line}: Skipping] !!")
                self.skip_to_recovery(err_line)
        self.match_val(parent, '}')

    def parse_print(self, parent):
        self.advance(); parent.add("'print'")
        self.match_val(parent, '(')
        self.parse_expr(parent)
        self.match_val(parent, ')')
        self.require_semicolon(parent)

class LL1Parser:
    def __init__(self):
        self.table = self._build()

    def _build(self):
        table = {nt: {t: None for t in TERMINALS} for nt in NON_TERMINALS}
        table["S"]["int"]     = ["Decl"]
        table["S"]["float"]   = ["Decl"]
        table["S"]["id"]      = ["Assign"]
        table["S"]["CONTROL"] = ["ControlStmt"]
        table["S"]["print"]   = ["PrintStmt"]
        table["S"]["}"]       = []

        table["Decl"]["int"]   = ["int",   "id", "Init"]
        table["Decl"]["float"] = ["float", "id", "Init"]
        table["Init"][";"]    = [";"]
        table["Init"]["="]    = ["=", "E", ";"]

        table["Assign"]["id"] = ["id", "=", "E", ";"]

        table["ControlStmt"]["CONTROL"] = ["CONTROL", "(", "E", ")", "Block", "ElseClause"]
        table["ElseClause"]["}"]        = []
        table["ElseClause"]["$"]        = []

        table["PrintStmt"]["id"] = ["id", "(", "E", ")", ";"]

        table["Block"]["{"]   = ["{", "S", "}"]

        table["E"]["id"]  = ["id",  "E_Prime"]
        table["E"]["num"] = ["num", "E_Prime"]
        table["E"]["("]   = ["(",   "E", ")", "E_Prime"]

        table["E_Prime"]["OP"] = ["OP", "E"]
        for tok in (";", ")", "{", "}"):
            table["E_Prime"][tok] = []
        return table

    def _tokenize(self, tokens):
        buf = []
        for t in tokens:
            v, k = t['value'], t['kind']
            if v in ("int", "float", ";", "=", "(", ")", "{", "}"):
                buf.append(v)
            elif v in ("if", "while"):
                buf.append("CONTROL")
            elif v in AUG_ASSIGN:
                buf.append("ASSIGN_OP")
            elif v in ALL_OPS or v in UNARY_OPS:
                buf.append("OP")
            elif k == 'ID':
                buf.append("id")
            elif k == 'VALUE':
                buf.append("num")
        buf.append("$")
        return buf

    def parse(self, tokens):
        print("\n" + "="*20 + " LL(1) STACK TRACE " + "="*20)
        buf   = self._tokenize(tokens)
        stack = ["$", "S"]
        idx   = 0
        print(f"{'STACK':<50} | {'INPUT':<35} | ACTION")
        print("-" * 100)
        limit = 0
        while stack and limit < 300:
            limit += 1
            top  = stack[-1]
            curr = buf[idx]
            ss   = " ".join(stack)
            ib   = " ".join(buf[idx:])
            if top == curr:
                if top == "$":
                    print(f"{ss:<50} | {ib:<35} | ACCEPT"); break
                print(f"{ss:<50} | {ib:<35} | MATCH '{top}'")
                stack.pop(); idx += 1
            elif top in NON_TERMINALS:
                prod = self.table[top].get(curr)
                if prod is not None:
                    stack.pop()
                    for s in reversed(prod): stack.append(s)
                    rhs = " ".join(prod) if prod else "ε"
                    print(f"{' '.join(stack):<50} | {ib:<35} | Output {top} -> {rhs}")
                else:
                    print(f"{ss:<50} | {ib:<35} | ERROR: No entry for ({top}, {curr})"); break
            else:
                print(f"{ss:<50} | {ib:<35} | ERROR: Expected '{top}', got '{curr}'"); break

class ShiftReduceParser:

    RULES = [
        ("CONTROL ( E ) Block ElseClause", "ControlStmt"),
        ("CONTROL ( E ) Block",            "ControlStmt"),
        ("ControlStmt else Block",          "ControlStmt"),
        ("{ S }",                           "Block"),
        ("{ }",                             "Block"),
        ("int id = E ;",                    "Decl"),
        ("int id ;",                        "Decl"),
        ("float id = E ;",                  "Decl"),
        ("float id ;",                      "Decl"),
        ("id = E ;",                        "Assign"),
        ("id ASSIGN_OP E ;",               "Assign"),
        ("id ( E ) ;",                      "PrintStmt"),
        ("E OP E",                          "E"),
        ("id OP E",                         "E"),
        ("OP E",                            "E"),
        ("( E )",                           "E"),
        ("id = E",                          "E"),
        ("id",                              "E"),
        ("num",                             "E"),
        ("else Block",                      "ElseClause"),
        ("Decl",                            "S"),
        ("Assign",                          "S"),
        ("ControlStmt",                     "S"),
        ("Block",                           "S"),
        ("PrintStmt",                       "S"),
        ("ElseClause",                      "S"),
    ]

    def _tokenize(self, tokens):
        buf = []
        for t in tokens:
            v, k = t['value'], t['kind']
            if v in ("int", "float", ";", "=", "(", ")", "{", "}"):
                buf.append(v)
            elif v == 'else':
                buf.append("else")
            elif v == 'print':
                buf.append("id")
            elif v in ("if", "while"):
                buf.append("CONTROL")
            elif v in AUG_ASSIGN:
                buf.append("ASSIGN_OP")
            elif v in ALL_OPS or v in UNARY_OPS:
                buf.append("OP")
            elif k == 'ID':
                buf.append("id")
            elif k == 'VALUE':
                buf.append("num")
        buf.append("$")
        return buf

    def parse(self, tokens):
        print("\n" + "="*20 + " SHIFT-REDUCE STACK TRACE " + "="*20)
        stack = []
        buf   = self._tokenize(tokens)
        idx   = 0
        print(f"{'STACK':<60} | {'INPUT':<35} | ACTION")
        print("-" * 110)

        for _ in range(300):
            reduced = False
            for handle, lhs in self.RULES:
                h_split = handle.split()
                h_len   = len(h_split)
                if len(stack) < h_len: continue
                if " ".join(stack[-h_len:]) != handle: continue

                nxt = buf[idx] if idx < len(buf) else "$"

                if handle == "id" and nxt in ("=", "ASSIGN_OP", "("):
                    continue
                if handle == "id":
                    pos = len(stack) - 1
                    if pos > 0 and stack[pos-1] in ("int", "float"):
                        continue
                if handle == "id = E":
                    if nxt != ")" or "CONTROL" not in stack:
                        continue
                if handle in ("E OP E", "id OP E") and nxt == "OP":
                    continue
                if handle == "num" and nxt == "OP":
                    continue
                if handle == "( E )":
                    paren_pos = len(stack) - h_len
                    if paren_pos >= 0 and "CONTROL" in stack[:paren_pos+1]:
                        continue
                if handle == "OP E":
                    op_pos = len(stack) - h_len
                    if op_pos > 0 and stack[op_pos-1] not in ("(", "CONTROL"):
                        continue
                if handle == "id" and nxt == "OP":
                    continue

                stack = stack[:-h_len]
                stack.append(lhs)
                remaining = " ".join(buf[idx:])
                print(f"{' '.join(stack):<60} | {remaining:<35} | REDUCE: {lhs} -> {handle}")
                reduced = True
                break

            if reduced: continue

            if buf[idx] != "$":
                tok = buf[idx]; stack.append(tok); idx += 1
                remaining = " ".join(buf[idx:])
                print(f"{' '.join(stack):<60} | {remaining:<35} | SHIFT  '{tok}'")
            else:
                accept_stacks = (["S"], ["Decl"], ["Assign"], ["PrintStmt"],
                                 ["ControlStmt"], ["Block"], ["ElseClause"])
                if stack in accept_stacks or all(x == "S" for x in stack):
                    print(f"{' '.join(stack):<60} | {'$':<35} | ACCEPT")
                else:
                    print(f"{' '.join(stack):<60} | {'$':<35} | ERROR: Cannot reduce — {stack}")
                break

def group_statements(tokens):
    groups, i = [], 0
    n = len(tokens)

    def consume_block(group, start):
        depth, started = 0, False
        j = start
        while j < n:
            tok = tokens[j]; group.append(tok)
            if tok['value'] == '{':   depth += 1; started = True
            elif tok['value'] == '}':
                depth -= 1
                if started and depth == 0: return j + 1
            j += 1
        return j

    while i < n:
        t = tokens[i]
        if t['value'] in ('if', 'while'):
            group = [tokens[i]]; i += 1
            if i < n and tokens[i]['value'] == '(':
                depth = 0
                while i < n:
                    tok = tokens[i]; group.append(tok)
                    if tok['value'] == '(': depth += 1
                    elif tok['value'] == ')':
                        depth -= 1
                        if depth == 0: i += 1; break
                    i += 1
            if i < n and tokens[i]['value'] == '{':
                i = consume_block(group, i)
            else:
                while i < n:
                    tok = tokens[i]; group.append(tok); i += 1
                    if tok['value'] == ';': break
            while i < n and tokens[i]['value'] == 'else':
                group.append(tokens[i]); i += 1
                if i < n and tokens[i]['value'] == 'if':
                    group.append(tokens[i]); i += 1
                    if i < n and tokens[i]['value'] == '(':
                        depth = 0
                        while i < n:
                            tok = tokens[i]; group.append(tok)
                            if tok['value'] == '(': depth += 1
                            elif tok['value'] == ')':
                                depth -= 1
                                if depth == 0: i += 1; break
                            i += 1
                if i < n and tokens[i]['value'] == '{':
                    i = consume_block(group, i)
                elif i < n:
                    while i < n:
                        tok = tokens[i]; group.append(tok); i += 1
                        if tok['value'] == ';': break
            groups.append(group)
        else:
            group = []
            while i < n:
                tok = tokens[i]; group.append(tok); i += 1
                if tok['value'] == ';': break
                if i < n:
                    nxt = tokens[i]
                    if nxt['line'] > tok['line'] and nxt['value'] in STMT_STARTERS:
                        break
            if group: groups.append(group)

    return groups

class TACGenerator:

    BOOL_LITERALS  = {'true', 'false'}
    VALID_OPS      = set(ALL_OPS) | set(UNARY_OPS)
    SYNTAX_SENTINELS = {'MISSING_CLOSE_PAREN', 'INVALID_CALL'}

    def __init__(self, sem_errors=None, int_vars=None):
        self.quads      = []
        self.temp_cnt   = 0
        self.label_cnt  = 0
        self.tac_errors = []
        self._tainted   = set()
        self._int_vars  = set(int_vars) if int_vars else set()
        if sem_errors:
            import re as _re
            for msg in sem_errors:
                m = _re.search(r"variable \'(\w+)\'", msg)
                if m:
                    self._tainted.add(m.group(1))

    def new_temp(self):
        self.temp_cnt += 1
        return f"t{self.temp_cnt}"

    def new_label(self):
        self.label_cnt += 1
        return f"L{self.label_cnt}"

    def emit(self, op, arg1='', arg2='', result=''):
        self.quads.append([op, str(arg1), str(arg2), str(result)])

    def generate(self, ast_root):
        for child in ast_root.children:
            self._gen_stmt(child)

    def _gen_stmt(self, node):
        name = node.name
        if name == 'Stmt':
            for ch in node.children:
                self._gen_stmt(ch)
        elif name == 'Decl':
            self._gen_decl(node)
        elif name == 'Assign':
            self._gen_assign(node)
        elif name == 'IfStmt':
            self._gen_if(node)
        elif name == 'WhileStmt':
            self._gen_while(node)
        elif name == 'PrintStmt':
            self._gen_print(node)
        elif name == 'Block':
            self._gen_block(node)

    def _gen_decl(self, node):
        children_vals = [c.name for c in node.children]
        type_tok = self._unquote(children_vals[0])
        id_tok   = self._unquote(children_vals[1])
        self.emit('decl', type_tok, '', id_tok)

        expr_child = next((c for c in node.children if c.name == 'Expr'), None)
        if not expr_child:
            return

        if self._expr_has_sentinel(expr_child):
            err = (f"TAC ERROR: Declaration of '{id_tok}' has a syntax error "
                   f"(missing ')') — assignment suppressed")
            self.tac_errors.append(err)
            self.emit('TAC_ERROR', '<syntax_error>', 'missing_paren', id_tok)
            return

        leaves = self._flatten_leaves(expr_child)

        if len(leaves) == 1 and leaves[0] in self.BOOL_LITERALS:
            err = (f"TAC ERROR: Cannot assign boolean '{leaves[0]}' "
                   f"to {type_tok} '{id_tok}' — quad suppressed")
            self.tac_errors.append(err)
            self.emit('TAC_ERROR', leaves[0], f'bool->{type_tok}', id_tok)
            return

        if id_tok in self._tainted:
            err = (f"TAC ERROR: '{id_tok}' has a type mismatch "
                   f"(semantic phase) — assignment quad suppressed")
            self.tac_errors.append(err)
            self.emit('TAC_ERROR', '<type_mismatch>', '', id_tok)
            return

        val = self._gen_expr(expr_child)
        self.emit('copy', val, '', id_tok)

    def _gen_assign(self, node):
        children = node.children
        id_tok = self._unquote(children[0].name)
        op_tok = self._unquote(children[1].name)
        expr_child = next((c for c in children if c.name == 'Expr'), None)

        if expr_child and self._expr_has_sentinel(expr_child):
            if self._node_has_specific_sentinel(expr_child, 'INVALID_CALL'):
                call_id = self._find_invalid_call_id(expr_child)
                if call_id and call_id in self._int_vars | self._get_all_declared():
                    err = (f"TAC ERROR: Assignment to '{id_tok}' skipped — "
                           f"'{call_id}' is a declared variable, not a function; "
                           f"cannot call '{call_id}(...)'")
                else:
                    err = (f"TAC ERROR: Assignment to '{id_tok}' skipped — "
                           f"expression contains an invalid function call")
                self.tac_errors.append(err)
                self.emit('TAC_ERROR', f'<invalid_call:{call_id}>' if call_id else '<invalid_call>',
                          'var_not_func', id_tok)
            else:
                err = (f"TAC ERROR: Assignment to '{id_tok}' skipped — "
                       f"expression has a syntax error (missing ')')")
                self.tac_errors.append(err)
                self.emit('TAC_ERROR', '<syntax_error>', 'missing_paren', id_tok)
            return

        rhs = self._gen_expr(expr_child) if expr_child else '?'

        if expr_child:
            rhs_leaves = self._flatten_leaves(expr_child)
            if (len(rhs_leaves) == 1 and '.' in rhs_leaves[0]
                    and id_tok in self._int_vars):
                err = (f"TAC ERROR: Cannot assign float literal '{rhs_leaves[0]}' "
                       f"to int variable '{id_tok}' — quad suppressed")
                self.tac_errors.append(err)
                self.emit('TAC_ERROR', rhs_leaves[0], 'float->int', id_tok)
                return

        if op_tok == '=':
            self.emit('copy', rhs, '', id_tok)
        else:
            base_op = op_tok[0]
            t = self.new_temp()
            self.emit(base_op, id_tok, rhs, t)
            self.emit('copy', t, '', id_tok)

    def _gen_if(self, node):
        cond_node = next((c for c in node.children if c.name == 'Condition'), None)
        blocks    = [c for c in node.children if c.name in ('Block', 'Stmt')]
        else_node = next((c for c in node.children if c.name == 'ElseClause'), None)

        l_false = self.new_label()
        l_end   = self.new_label()

        cond_val = self._gen_condition_guarded(cond_node, 'if')
        self.emit('if_false', cond_val, '', l_false)

        if blocks:
            self._gen_stmt(blocks[0])

        if else_node:
            self.emit('goto', '', '', l_end)
            self.emit('label', '', '', l_false)
            for ch in else_node.children:
                if ch.name not in ("'else'",):
                    self._gen_stmt(ch)
            self.emit('label', '', '', l_end)
        else:
            self.emit('label', '', '', l_false)
            self.emit('label', '', '', l_end)

    def _gen_while(self, node):
        cond_node = next((c for c in node.children if c.name == 'Condition'), None)
        body      = next((c for c in node.children if c.name in ('Block', 'Stmt')), None)

        l_start = self.new_label()
        l_end   = self.new_label()

        self.emit('label', '', '', l_start)
        cond_val = self._gen_condition_guarded(cond_node, 'while')
        self.emit('if_false', cond_val, '', l_end)
        if body:
            self._gen_stmt(body)
        self.emit('goto', '', '', l_start)
        self.emit('label', '', '', l_end)

    def _gen_print(self, node):
        expr_child = next((c for c in node.children if c.name == 'Expr'), None)
        val = self._gen_expr(expr_child) if expr_child else '?'
        self.emit('print', val, '', '')

    def _gen_block(self, node):
        for ch in node.children:
            if ch.name not in ("'{'", "'}'"):
                self._gen_stmt(ch)

    def _gen_condition_guarded(self, cond_node, ctx='if'):
        if cond_node is None:
            err = f"TAC ERROR: '{ctx}' has no condition — using '0' as fallback"
            self.tac_errors.append(err)
            self.emit('TAC_COND_ERROR', ctx, 'no_condition', '0')
            return '0'

        if self._node_has_sentinel(cond_node):
            err = (f"TAC ERROR: '{ctx}' condition has a syntax error "
                   f"(missing ')') — using '0' as fallback")
            self.tac_errors.append(err)
            self.emit('TAC_COND_ERROR', ctx, 'missing_paren', '0')
            return '0'

        tokens = self._collect_tokens(cond_node)
        if not tokens:
            err = f"TAC ERROR: '{ctx}' condition is empty — using '0' as fallback"
            self.tac_errors.append(err)
            self.emit('TAC_COND_ERROR', ctx, 'empty_condition', '0')
            return '0'
        if len(tokens) == 1:
            return tokens[0]
        return self._reduce_tokens(tokens)

    def _gen_expr(self, node):
        if node is None:
            return '?'
        tokens = self._collect_tokens(node)
        if not tokens:
            return '?'
        if len(tokens) == 1:
            return tokens[0]
        return self._reduce_tokens(tokens)

    def _expr_has_sentinel(self, node):
        return self._node_has_sentinel(node)

    def _node_has_sentinel(self, node):
        if not node.children:
            return self._unquote(node.name) in self.SYNTAX_SENTINELS
        return any(self._node_has_sentinel(ch) for ch in node.children)

    def _node_has_specific_sentinel(self, node, sentinel):
        if not node.children:
            return self._unquote(node.name) == sentinel
        return any(self._node_has_specific_sentinel(ch, sentinel) for ch in node.children)

    def _find_invalid_call_id(self, node):
        children = node.children
        for i, ch in enumerate(children):
            raw = self._unquote(ch.name)
            if raw == 'INVALID_CALL' and i > 0:
                return self._unquote(children[i - 1].name)
            result = self._find_invalid_call_id(ch)
            if result:
                return result
        return None

    def _get_all_declared(self):
        return self._int_vars

    def _collect_tokens(self, node):
        items = []
        for ch in node.children:
            raw = self._unquote(ch.name)
            if raw in self.SYNTAX_SENTINELS:
                continue
            if ch.name == 'Expr' or (ch.children and raw not in ('(', ')', ';')):
                sub = self._gen_expr(ch)
                if sub and sub != '?':
                    items.append(('val', sub))
            elif raw in (';', '{', '}'):
                pass
            else:
                items.append(('tok', raw))
        return self._group_parens(items)

    def _group_parens(self, items):
        tokens = []
        i = 0
        while i < len(items):
            kind, val = items[i]
            if kind == 'tok' and val == '(':
                depth = 1
                group = []
                i += 1
                while i < len(items) and depth > 0:
                    k2, v2 = items[i]
                    if k2 == 'tok' and v2 == '(':
                        depth += 1; group.append((k2, v2))
                    elif k2 == 'tok' and v2 == ')':
                        depth -= 1
                        if depth > 0:
                            group.append((k2, v2))
                    else:
                        group.append((k2, v2))
                    i += 1
                sub_tokens = self._group_parens(group)
                if not sub_tokens:
                    pass
                elif len(sub_tokens) == 1:
                    tokens.append(sub_tokens[0])
                else:
                    t = self._reduce_tokens(list(sub_tokens))
                    tokens.append(t)
            elif kind == 'tok' and val == ')':
                i += 1
            else:
                tokens.append(val)
                i += 1
        return tokens

    def _reduce_tokens(self, tokens):
        while tokens and tokens[0] in ('!', '-'):
            op      = tokens.pop(0)
            operand = tokens.pop(0) if tokens else '?'
            t       = self.new_temp()
            self.emit('not' if op == '!' else 'uminus', operand, '', t)
            tokens.insert(0, t)

        if not tokens:
            return '?'

        result = tokens[0]
        i = 1
        while i < len(tokens):
            op = tokens[i]
            if op not in self.VALID_OPS:
                break
            rhs = tokens[i + 1] if i + 1 < len(tokens) else '?'
            t = self.new_temp()
            self.emit(op, result, rhs, t)
            result = t
            i += 2
        return result

    def _flatten_leaves(self, node):
        if not node.children:
            raw = self._unquote(node.name)
            if raw in (';', '{', '}', '(', ')'):
                return []
            return [raw]
        result = []
        for ch in node.children:
            result.extend(self._flatten_leaves(ch))
        return result

    @staticmethod
    def _unquote(s):
        if s.startswith("'") and s.endswith("'"):
            return s[1:-1]
        return s

    def display(self):
        print("\n" + "=" * 70)
        print("  THREE-ADDRESS CODE  (Quadruples Representation)")
        print("=" * 70)
        print(f"\n  Format: (op, arg1, arg2, result)")
        print(f"\n  {'#':<5} {'op':<16} {'arg1':<14} {'arg2':<14} {'result'}")
        print("  " + "-" * 60)
        for i, (op, a1, a2, res) in enumerate(self.quads):
            print(f"  {i:<5} {op:<16} {a1:<14} {a2:<14} {res}")
        print("=" * 70)

        if self.tac_errors:
            print(f"\n  TAC ERRORS ({len(self.tac_errors)}):")
            print("  " + "-" * 60)
            for te in self.tac_errors:
                print(f"  !! {te}")
        else:
            print("\n  No TAC-level errors detected.")

        print("\n  Readable TAC:")
        print("  " + "-" * 60)
        for i, (op, a1, a2, res) in enumerate(self.quads):
            if op == 'TAC_ERROR':
                if a2 == 'var_not_func':
                    call_id = a1.replace('<invalid_call:', '').rstrip('>')
                    line = (f"  !! TAC_ERROR: '{res}' assignment skipped "
                            f"— '{call_id}' is a declared variable, not a function; "
                            f"cannot call '{call_id}(...)'")
                elif a2 == 'invalid_call':
                    line = (f"  !! TAC_ERROR: '{res}' assignment skipped "
                            f"— expression contains an invalid function call")
                elif a2 == 'missing_paren':
                    line = (f"  !! TAC_ERROR: '{res}' assignment skipped "
                            f"— expression has a missing ')'")
                elif a2.startswith('float->'):
                    line = (f"  !! TAC_ERROR: cannot assign float literal '{a1}' "
                            f"to int variable '{res}' — suppressed")
                elif a2.startswith('bool->'):
                    line = (f"  !! TAC_ERROR: cannot assign boolean '{a1}' "
                            f"to {a2.split('->')[1]} variable '{res}' — suppressed")
                elif a1 == '<type_mismatch>':
                    line = (f"  !! TAC_ERROR: '{res}' has a semantic type mismatch "
                            f"— assignment suppressed")
                else:
                    line = (f"  !! TAC_ERROR: invalid assignment of '{a1}' "
                            f"to '{res}' — suppressed")
            elif op == 'TAC_COND_ERROR':
                if a2 == 'missing_paren':
                    line = (f"  !! TAC_COND_ERROR: '{a1}' condition has a missing ')' "
                            f"— branch always skips body (fallback = 0)")
                else:
                    line = (f"  !! TAC_COND_ERROR: '{a1}' has {a2} "
                            f"— branch defaults to skip")
            elif op == 'label':
                line = f"{res}:"
            elif op == 'decl':
                line = f"  declare {a1} {res}"
            elif op == 'copy':
                line = f"  {res} = {a1}"
            elif op == 'goto':
                line = f"  goto {res}"
            elif op == 'if_false':
                line = f"  if_false {a1} goto {res}"
            elif op == 'param':
                line = f"  param {a1}"
            elif op == 'print':
                line = f"  call print, {a1}"
            elif op in ('not', 'uminus'):
                sym = '!' if op == 'not' else '-'
                line = f"  {res} = {sym}{a1}"
            else:
                line = f"  {res} = {a1} {op} {a2}"
            print(f"  {i:<4} {line}")
        print("=" * 70)

class Optimizer:

    ARITH_OPS = {'+', '-', '*', '/', '%'}

    def __init__(self, quads):
        self.original      = [list(q) for q in quads]
        self.optimized     = [list(q) for q in quads]
        self.fold_log      = []
        self.dce_log       = []
        self._original_len = len(quads) 

    def optimize(self):
        self._copy_propagation()
        self._constant_folding()
        self._dead_code_elimination()
        return self.optimized

    def _copy_propagation(self):
        self.prop_log = []

        write_count = {}
        for quad in self.optimized:
            res = quad[3]
            if res:
                write_count[res] = write_count.get(res, 0) + 1

        prop_map = {}
        for quad in self.optimized:
            op, a1, _, res = quad
            if (op == 'copy'
                    and res
                    and res.startswith('t')
                    and res[1:].isdigit()
                    and write_count.get(res, 0) == 1):
                prop_map[res] = a1

        if not prop_map:
            return

        for i, quad in enumerate(self.optimized):
            op, a1, a2, res = quad
            changed = False
            new_a1, new_a2 = a1, a2
            if a1 in prop_map and res != a1:
                new_a1 = prop_map[a1]
                self.prop_log.append(
                    f"  Quad {i:>3}: arg1 '{a1}' -> '{new_a1}' (copy-propagated)"
                )
                changed = True
            if a2 in prop_map and res != a2:
                new_a2 = prop_map[a2]
                self.prop_log.append(
                    f"  Quad {i:>3}: arg2 '{a2}' -> '{new_a2}' (copy-propagated)"
                )
                changed = True
            if changed:
                self.optimized[i] = [op, new_a1, new_a2, res]

    def _constant_folding(self):
        changed = True
        while changed:
            changed = False
            for i, quad in enumerate(self.optimized):
                op, a1, a2, res = quad
                if op not in self.ARITH_OPS:
                    continue
                if not (self._is_number(a1) and self._is_number(a2)):
                    continue

                v1, v2 = float(a1), float(a2)
                if op == '+':   val = v1 + v2
                elif op == '-': val = v1 - v2
                elif op == '*': val = v1 * v2
                elif op == '%': val = v1 % v2
                elif op == '/':
                    if v2 == 0.0:
                        continue  
                    val = v1 / v2

                val_str = str(int(val)) if val == int(val) else str(round(val, 6))

                self.fold_log.append(
                    f"  Quad {i:>3}: ({op}, {a1}, {a2}, {res})"
                    f"  ->  (copy, {val_str}, , {res})  [folded at compile time]"
                )
                self.optimized[i] = ['copy', val_str, '', res]

                for j in range(i + 1, len(self.optimized)):
                    q = self.optimized[j]
                    if q[1] == res:
                        q[1] = val_str
                    if q[2] == res:
                        q[2] = val_str

                changed = True  

    def _dead_code_elimination(self):
        used = set()
        for quad in self.optimized:
            op, a1, a2, _ = quad
            if op in ('label', 'decl'):
                continue
            if a1 and a1 not in ('', '?'):
                used.add(a1)
            if a2 and a2 not in ('', '?'):
                used.add(a2)

        kept = []
        for i, quad in enumerate(self.optimized):
            op, a1, a2, res = quad
            is_temp = bool(res and res.startswith('t') and res[1:].isdigit())
            if is_temp and res not in used:
                self.dce_log.append(
                    f"  Quad {i:>3}: ({op}, {a1}, {a2}, {res})  [DEAD — result '{res}' never read]"
                )
                continue  
            kept.append(quad)
        self.optimized = kept

    def display_before(self):
        self._display_quads(self.original, "INTERMEDIATE CODE — BEFORE OPTIMIZATION")

    def display_after(self):
        self._display_quads(self.optimized, "INTERMEDIATE CODE — AFTER OPTIMIZATION")

    def display_report(self):
        print("\n" + "=" * 70)
        print("  OPTIMIZATION REPORT")
        print("=" * 70)
        print(f"  Techniques applied (in order):")
        print(f"    1. Copy Propagation           — replaces temp copies with original operands")
        print(f"    2. Constant Folding            — evaluates constant arithmetic at compile time")
        print(f"    3. Dead Code Elimination       — removes unused temporary assignments")
        print()
        print(f"  Quads before optimization : {self._original_len-1}")
        print(f"  Quads after  optimization : {len(self.optimized)-1}")
        print(f"  Quads eliminated          : {self._original_len - len(self.optimized)}")
        print()

        prop_log = getattr(self, 'prop_log', [])
        if prop_log:
            print(f"  [Copy Propagation] — {len(prop_log)} substitution(s):")
            for entry in prop_log:
                print(entry)
        else:
            print("  [Copy Propagation] — no propagatable copies found.")

        print()
        if self.fold_log:
            print(f"  [Constant Folding] — {len(self.fold_log)} substitution(s):")
            for entry in self.fold_log:
                print(entry)
        else:
            print("  [Constant Folding] — no foldable constants found.")

        print()
        if self.dce_log:
            print(f"  [Dead Code Elimination] — {len(self.dce_log)} dead quad(s) removed:")
            for entry in self.dce_log:
                print(entry)
        else:
            print("  [Dead Code Elimination] — no dead temporaries found.")
        print("=" * 70)

    @staticmethod
    def _display_quads(quads, title):
        print("\n" + "=" * 70)
        print(f"  {title}")
        print("=" * 70)
        print(f"  {'#':<5} {'op':<16} {'arg1':<14} {'arg2':<14} {'result'}")
        print("  " + "-" * 60)
        if not quads:
            print("  (empty)")
        for i, quad in enumerate(quads):
            op, a1, a2, res = quad
            print(f"  {i:<5} {op:<16} {a1:<14} {a2:<14} {res}")
        print("=" * 70)

    @staticmethod
    def _is_number(s):
        try:
            float(s)
            return True
        except (ValueError, TypeError):
            return False

class TargetCodeGenerator:

    _ARITH  = {'+': 'ADD', '-': 'SUB', '*': 'MUL', '/': 'DIV', '%': 'MOD'}
    _CMP    = {'==': 'CMP_EQ', '!=': 'CMP_NE',
               '<':  'CMP_LT', '>':  'CMP_GT',
               '<=': 'CMP_LE', '>=': 'CMP_GE'}
    _BOOL   = {'&&': 'AND', '||': 'OR'}

    def __init__(self, quads, symbol_table_entries=None):
        self.quads        = quads
        self.asm          = []
        self.var_map      = {}
        self.temp_map     = {}
        self._sp_offset   = 0

        if symbol_table_entries:
            for e in symbol_table_entries:
                self.var_map[e['name']] = f"[BP+{e['offset']}]"

    def generate(self):
        self._emit("; " + "=" * 66)
        self._emit(";  PSEUDO-ASSEMBLY — TARGET CODE")
        self._emit(";  Generated by Phase II  (Optimization & Target Code Generation)")
        self._emit("; " + "=" * 66)
        self._emit(";  Registers : R0 (accumulator)  R1, R2 (operands)  BP  SP")
        self._emit(";  Variables : [BP+offset]   Temporaries : [SP-offset]")
        self._emit("; " + "-" * 66)
        self._emit("")
        self._emit("PROG_START:")
        self._emit("    PUSH  BP              ; save caller's base pointer")
        self._emit("    MOV   BP, SP          ; establish new stack frame")
        self._emit("")

        for quad in self.quads:
            self._translate(*quad)

        self._emit("")
        self._emit("PROG_END:")
        self._emit("    POP   BP              ; restore base pointer")
        self._emit("    HALT                  ; end of program")
        return self.asm

    def _translate(self, op, a1, a2, res):
        """Map one TAC quad to one or more assembly instructions."""

        if op.startswith('TAC'):
            self._emit(f"; [SUPPRESSED — {op}: {a1}]")
            return

        if op == 'decl':
            addr = self._mem(res)
            self._emit(f"; --- declare {a1} {res} ---")
            self._emit(f"    MOV   {addr}, #0       ; {res} initialised to 0")
            return

        if op == 'copy':
            src = self._operand(a1)
            dst = self._mem(res)
            self._emit(f"; {res} = {a1}")
            self._emit(f"    MOV   R0, {src}")
            self._emit(f"    MOV   {dst}, R0")
            return

        if op in self._ARITH:
            instr = self._ARITH[op]
            src1, src2 = self._operand(a1), self._operand(a2)
            dst = self._mem(res)
            self._emit(f"; {res} = {a1} {op} {a2}")
            self._emit(f"    MOV   R1, {src1}")
            self._emit(f"    MOV   R2, {src2}")
            self._emit(f"    {instr:<6} R0, R1, R2")
            self._emit(f"    MOV   {dst}, R0")
            return

        if op in self._CMP:
            instr = self._CMP[op]
            src1, src2 = self._operand(a1), self._operand(a2)
            dst = self._mem(res)
            self._emit(f"; {res} = ({a1} {op} {a2})")
            self._emit(f"    MOV   R1, {src1}")
            self._emit(f"    MOV   R2, {src2}")
            self._emit(f"    {instr:<10} R0, R1, R2    ; R0=1 if true, 0 if false")
            self._emit(f"    MOV   {dst}, R0")
            return

        if op in self._BOOL:
            instr = self._BOOL[op]
            src1, src2 = self._operand(a1), self._operand(a2)
            dst = self._mem(res)
            self._emit(f"; {res} = ({a1} {op} {a2})")
            self._emit(f"    MOV   R1, {src1}")
            self._emit(f"    MOV   R2, {src2}")
            self._emit(f"    {instr:<6} R0, R1, R2")
            self._emit(f"    MOV   {dst}, R0")
            return

        if op == 'uminus':
            src = self._operand(a1)
            dst = self._mem(res)
            self._emit(f"; {res} = -{a1}")
            self._emit(f"    MOV   R1, {src}")
            self._emit(f"    NEG   R0, R1")
            self._emit(f"    MOV   {dst}, R0")
            return

        if op == 'not':
            src = self._operand(a1)
            dst = self._mem(res)
            self._emit(f"; {res} = !{a1}")
            self._emit(f"    MOV   R1, {src}")
            self._emit(f"    NOT   R0, R1")
            self._emit(f"    MOV   {dst}, R0")
            return

        if op == 'label':
            self._emit(f"\n{res}:")
            return

        if op == 'goto':
            self._emit(f"; unconditional branch")
            self._emit(f"    JMP   {res}")
            return

        if op == 'if_false':
            src = self._operand(a1)
            self._emit(f"; if NOT ({a1}) goto {res}  (branch-if-false)")
            self._emit(f"    MOV   R0, {src}")
            self._emit(f"    CMP   R0, #0          ; test condition")
            self._emit(f"    JE    {res}            ; jump when condition is false")
            return
        
        if op == 'param':
            src = self._operand(a1)
            self._emit(f"; push arg for print: {a1}")
            self._emit(f"    MOV   R0, {src}")
            self._emit(f"    PUSH  R0")
            return

        if op == 'print':
            src = self._operand(a1)
            self._emit(f"; print({a1})")
            self._emit(f"    MOV   R0, {src}")
            self._emit(f"    SYSCALL PRINT, R0")
            return

        if op == 'TAC_COND_ERROR':
            self._emit(f"; [COND ERROR: {a1} — {a2}]")
            return

        self._emit(f"; [UNKNOWN op '{op}' — skipped]")

    def _mem(self, name):
        if name in self.var_map:
            return self.var_map[name]
        if name and name[0] == 't' and name[1:].isdigit():
            if name not in self.temp_map:
                self._sp_offset += 4
                self.temp_map[name] = f"[SP-{self._sp_offset}]"
            return self.temp_map[name]
        return f"[{name}]"   # fallback

    def _operand(self, s):
        try:
            float(s)
            return f"#{s}"
        except (ValueError, TypeError):
            pass
        if not s or s in ('', '?'):
            return '#0'
        return self._mem(s)

    def _emit(self, line):
        self.asm.append(line)

    def display(self):
        print("\n" + "=" * 70)
        print("  TARGET CODE — PSEUDO ASSEMBLY")
        print("=" * 70)
        if self.temp_map:
            print("  Temporary-to-stack mapping:")
            for t, addr in sorted(self.temp_map.items()):
                print(f"    {t:>4}  ->  {addr}")
            print()
        for line in self.asm:
            print(f"  {line}")
        print("=" * 70)


def compute_first_follow_display():
    print("\n" + "="*70)
    print("  FIRST & FOLLOW SET CONSTRUCTION")
    print("="*70)
    print("""
  Grammar Productions (simplified):
    S         -> Decl | Assign | ControlStmt | PrintStmt
    Decl      -> int id Init | float id Init
    Init      -> = E ; | ;
    Assign    -> id = E ; | id ASSIGN_OP E ;
    ControlStmt -> CONTROL ( E ) Block ElseClause
    ElseClause -> else Block | ε
    PrintStmt -> print ( E ) ;
    Block     -> { S* }
    E         -> id E' | num E' | ( E ) E' | ! E E'
    E'        -> OP E | ε
""")
    print("  FIRST set construction rules:")
    print("    • FIRST(terminal) = {terminal}")
    print("    • For production A -> α β:  FIRST(A) includes FIRST(α)")
    print("      If ε ∈ FIRST(α), also include FIRST(β)")
    print()
    for nt, fs in FIRST.items():
        print(f"  FIRST({nt:<15}) = {sorted(fs)}")
    print()
    print("  FOLLOW set construction rules:")
    print("    • FOLLOW(S) includes $ (start symbol)")
    print("    • For A -> α B β:  FOLLOW(B) includes FIRST(β) - {ε}")
    print("      If ε ∈ FIRST(β) or β is empty: FOLLOW(B) includes FOLLOW(A)")
    print()
    for nt, fs in FOLLOW.items():
        print(f"  FOLLOW({nt:<14}) = {sorted(fs)}")
    print("="*70)

file_path = 'example.c'

if not os.path.exists(file_path):
    print(f"ERROR: File '{file_path}' not found.")
else:
    with open(file_path, 'r') as f:
        raw_content = f.read()

    clean_content = strip_comments(raw_content)

    display_lexical_specification()

    print("=" * 60)
    print("LEXICAL & SYNTAX ANALYSIS")
    print("=" * 60)
    print("\n--- LEXICAL ANALYSIS ---")
    for idx, line in enumerate(clean_content.splitlines()):
        if line.strip():
            idToken(line, idx + 1)

    missing_semi_errs   = check_missing_semicolons(token_stream)
    missing_boolop_errs = check_missing_bool_ops(token_stream)

    parser = SyntaxAnalyzer(token_stream)
    tree   = parser.parse()

    print("\n--- SYNTACTIC VALIDATION REPORT ---")
    all_errs  = lexical_errors + missing_semi_errs + missing_boolop_errs + parser.errors
    seen_errs = []
    if all_errs:
        print(f"\nCOMPILATION FAILED ({len(all_errs)} error(s)):")
        for e in all_errs:
            if e not in seen_errs:
                print(f"  >> {e}"); seen_errs.append(e)
    else:
        print("\n  COMPILATION SUCCESS — No errors found.")

    st = SymbolTable()
    sa = SemanticAnalyzer(st)
    sem_errors = sa.analyze(token_stream)

    if sem_errors:
        print("\nSEMANTIC ERRORS:")
        for e in sem_errors: print(f"  >> {e}")
    else:
        print("\n  No semantic errors found.")

    print("\n[LEFTMOST DERIVATION]")
    for i, step in enumerate(parser.lmd): print(f"  Step {i+1}: {step}")

    print("\n  [Approximate reversed LMD for RMD steps (skipping error states)]")
    clean_rmd = [s for s in parser.lmd if "ERROR" not in s]
    for i, step in enumerate(reversed(clean_rmd)): print(f"  Step {i+1}: {step}")

    print("\n[PARSE TREE]")
    print("Program"); tree.display()

    print("\n" + "=" * 60)
    print("PARSER EVALUATION (LL(1) & SHIFT-REDUCE)")
    print("=" * 60)

    compute_first_follow_display()

    ll1 = LL1Parser()
    sr  = ShiftReduceParser()
    stmt_groups = group_statements(token_stream)

    if stmt_groups:
        first_stmt = stmt_groups[0]
        stmt_str   = ' '.join(t['value'] for t in first_stmt)
        print(f"\nProcessing Statement: {stmt_str}")
        ll1.parse(first_stmt)
        print(f"\nProcessing Statement: {stmt_str}")
        sr.parse(first_stmt)

    print("\n" + "=" * 60)
    print("INTERMEDIATE CODE GENERATION (TAC — Quadruples)")
    print("=" * 60)

    int_vars = {e['name'] for e in st.all_entries if e['type'] == 'int'}

    tac_gen = TACGenerator(sem_errors=sem_errors, int_vars=int_vars)
    tac_gen.generate(tree)
    tac_gen.display()

    print("\n" + "=" * 60)
    print("OPTIMIZATION & TARGET CODE GENERATION")
    print("=" * 60)

    optimizer = Optimizer(tac_gen.quads)

    print("\n" + "=" * 60)
    print("INTERMEDIATE CODE BEFORE OPTIMIZATION")
    print("=" * 60)
    optimizer.display_before()

    optimizer.optimize()   

    print("\n" + "=" * 60)
    print("INTERMEDIATE CODE AFTER OPTIMIZATION")
    print("=" * 60)
    optimizer.display_after()

    print("\n" + "=" * 60)
    print("OPTIMIZATION REPORT")
    print("=" * 60)
    optimizer.display_report()

    print("\n" + "=" * 60)
    print("TARGET CODE GENERATION (PSEUDO ASSEMBLY)")
    print("=" * 60)

    tcg = TargetCodeGenerator(
        quads=optimizer.optimized,
        symbol_table_entries=st.all_entries
    )
    tcg.generate()
    tcg.display()
