# Compilers Project CPSC-323

### 10/4 Lexer - lexer()
- Tokens view identifiers, keywords, integers, reals, operators and other separators. 
- Blanks, tabs and newlines (collectively, "white space") are ignored except as they serve to separate tokens.
- Some white space is required to separate otherwise adjacent identifiers, keywords, reals and integers.

\<Identifier> - is a sequence of letters, digits, or "_". However, the first character must be a letter. Upper and lower cases are the same.  
\<Integer> is an unsigned decimal integer i.e., a sequence of decimal digits.  
\<Real> is an optional integer followed by "." and Integer, e.g., 123.00 or .001 but not 123.

## 11/8 Syntax Analyzer (parser)
- Rewrite grammar Rat26F to remove left recursion
- print out all productions rules used for analyzing the token
- Error handling: if syntax error occurs, print meaningful error message 

## 12/11 Symbol Table / Generate Assembly Code
- Every Identifier should be inserted into the a table and hold a lexeme and memory address
- Checks if identifier is already in table, be able to insert into table, and be able to printout all identifiers in table

- modify and add code to parser so that it produces Assembly code instructions
