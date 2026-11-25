# OWNER: Yaser   (bring to the Nov 21/22 meeting)
# Order matters: on a tie, the earlier line wins.
# Order: Spaces, Keywords, ID, NUM, Operators, Delimiters
# name        regex
WS            ( |\t|\n|\r)+
KW_IF         if
KW_THEN       then
KW_ELSE       else
KW_WHILE      while
KW_RETURN     return
KW_FOR        for
KW_BREAK      break
KW_CONTINUE   continue
KW_INT        int
KW_FLOAT      float
ID            [A-Za-z][A-Za-z0-9_]*
NUM           [0-9]+(\.[0-9]+)?
EQ            ==
NE            !=
LE            <=
GE            >=
ASSIGN        =
LT            <
GT            >
OP_PLUS       \+
OP_MINUS      -
OP_MUL        \*
OP_DIV        /
LPAREN        \(
RPAREN        \)
LBRACE        {
RBRACE        }
SEMI          ;
COMMA         ,
