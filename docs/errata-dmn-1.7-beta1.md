# DMN 1.7 Beta 1: errors found by the Markdown migration

Candidates for DMN 1.8 issues, found while converting DMN 1.7 Beta 1 to
Markdown. The Markdown keeps the 1.7 Beta 1 content as it is, except where
noted ("fixed in the Markdown").

## Characters

- **10.3.2.1 (string literals)**: the literal `"\ U01F4 0E"` is said to be "written "ὀ"" (U+1F40), but it means U+1F40E (🐎), as the same sentence says (fixed in the Markdown). The literal itself has stray spaces (`"\U01F40E"`).
- **Preface**: "OMG‟s" uses U+201F instead of an apostrophe (fixed in the Markdown).

## Grammar

- **S-FEEL rule 34 (9.2) merges two rules.** It reads "34 date time literal = (...) , "(" , string literal , ")" ;comparison = expression , ( "=" | "!=" | "<" | "<=" | ">" | ">=" ) , expression ;". The typed "34" is doubled, and the rule "comparison" (referenced by rule 3, "simple expression") is glued to rule 34 instead of being a rule of its own. The Markdown drops the stray "34" (rule numbers are generated) and keeps both rules in one item, as in 1.7. Fix: split into rules 34 "date time literal" and 35 "comparison", renumbering 35 to 37.

- **Rule "string literal" (S-FEEL 9.2 and FEEL 10.3.1.2)** writes the double quote character as `"""`: `string literal = """, { character - (""" | vertical space) | string escape sequence}, """ ;`. In ISO EBNF, a double quote is written `'"'`. Fix: `string literal = '"', { character - ('"' | vertical space) | string escape sequence}, '"' ;`. The Markdown keeps the 1.7 text. (Converter artifacts in the grammars were fixed: extra quotes before the dash in this rule, around the apostrophe in "additional name symbols", and around `".."` and `"@"` in "iteration context" and "at literal".)

## Figures in Clause 8

- **8.3.4 (DecisionRule metamodel)**: "Table 36 presents the attributes and model associations of the RuleAnnotation element"; Table 36 is the DecisionRule table, RuleAnnotation is Table 37. The Markdown refers to the RuleAnnotation table (fixed in the Markdown).
- **Figure 8-14** ("Crosstab with multiple output components"): the cell for rules 1.3/2.3 lacks the comma that the other three output cells have ("output entry 1.3 output entry 2.3").
- **"HC" vs "H"** (8.2.2): the text says "HC is a placeholder for hit policy indicator", but the schematic figures 8-5, 8-7 and 8-12 show "H".
- **"Output label" vs "output label"**: capitalised in Figures 8-5, 8-7, 8-9, 8-15 and 8-16, lower case in 8-12 to 8-14.
- **"OrderSize" vs "Ordersize"**: Figure 8-6 writes "OrderSize", Figures 8-8, 8-10 and 8-11 "Ordersize".

## Clause 6

- **Decision metamodel (business context)**: "any number of `impactedPerformance Indicators`, which are instances of `Performance Indicator`": the attribute is `impactedPerformanceIndicator` (as in the table of `Decision` attributes), and the BMM class `PerformanceIndicator`. Kept as published.

## Figures in Clause 7

- **Figure 7-5** ("Boxed invocation"): the "..." row comes between parameter 1 and parameter 2 instead of between parameter 2 and parameter n, unlike Figure 10-4.
- **Figure 7-4** ("Decision table with string literals"): shows the string literals with curly quotes; FEEL string literals use straight quotes ("HIGH"). The Markdown uses straight quotes.

## Clause 7

- **7.2.2.1 (typographical string literals)**: "SHALL conform to grammar rule 22 (name)", but FEEL rule 22 is *division*; *name* is rule 25. The Markdown links to the rule *name* (fixed in the Markdown; the conversion had linked rule 22).

- **List of FEEL built-in types**: "*date, time*, *date, and time*": the comma in "date, and time" is a typo (the Markdown writes `date and time`).
- **typeLanguage link**: the link text "http://www.w3.org/2001/XMLSchema”" has a stray closing curly quote.

## Clause 9 (S-FEEL)

- **9.4, intervals**: "is in the interval (e1..e2) ... if and only if o > e1 and o < e1" should read "o < e2".
- **9.4**: "Comparison operators (grammar rule 35)" points to the rule "white space"; the comparison rule is meant (see the merged rule 34 above).
- **"simple unitary test(s)"** should be "simple unary test(s)".
- The four interval conditions mix FEEL operators (`<`, `>`) with mathematical ≤ and ≥.

## Clause 11 (B-FEEL)

- **Table row `some x in null satisfies x>0`**: the B-FEEL result is given as `[]`; a quantified expression returns a boolean, and the text above says it returns false.
- **Table row `date("2021-01-01") + 7`**: the B-FEEL result `7` contradicts the conversion rules above (the number becomes a duration added to the date).
- **"grammar rules 49c, 49d"**: typed rule numbers (the Markdown links them).
- **"If FEEL is used in other languages ... a version number MUST be added"**: probably means B-FEEL.
- Many FEEL literals in the tables had curly quotes (`“x”`, `”1”`), now straight.

## Clause 3 (References)

- **[XFO]**: a stray "XQuery" follows the URL `https://www.w3.org/TR/xpath-functions/`. Not in the Markdown.
- **[PRR]**: the document number reads "formal/2009-12 01" (hyphen missing). The Markdown has `formal/2009-12-01`.

## Clause 4

- The summary of Clause 11 (B-FEEL) says it "provides examples of DMN used to model human and automated decision-making", which describes Clause 12.

## Clause 12 (examples)

- **Spelling in the example models**: "MartitalStatus" (bindings and the Applicant data sample; the text says MaritalStatus), "Stragegy", "WrittenCosts", "debt-toincome". Kept.
- **12.3 (ranked loan products)**: "see also clauses 0 and 10.6.1": a broken Word reference. Kept.
- **"the first four context entries (Figure 12-51)"**: the entries are in Figure 12-50. Kept.
- **Applicant data sample**: Expenses 100000, while the example context in Clause 10 has 3000. Kept; for the editors to decide.
- **Figure 12-36** (Type tProperty, XML representation) was an image of XML; it is a code listing in a table now (Table 12.x), so that the references to it keep their number.
- **Figures 12-30 to 12-33 are shifted by one**: "Requested Product input data sample" shows Bureau data, "Bureau Data input data sample" the output of the Bureau Strategy decision service, "Output of the Bureau Strategy Decision Service" the Routing output, and "Output of the Routing decision Service" the Requested product. (The Markdown puts each table under its own caption.)
- **"MartitalStatus"** in Applicant data and in the Application risk score invocation; the text says MaritalStatus.
- **"Stragegy"** in the output of the Bureau Strategy decision service.
- **Applicant data sample**: Monthly Expenses 100000 against Income 10000 makes affordability false, so Eligibility is INELIGIBLE and Strategy DECLINE, contradicting the output shown (THROUGH/NONE). Probably 1000.
- **Eligibility Table** calls Eligibility with 5 arguments; Eligibility has 6 parameters (Ratings is missing).
- **Loan Info** uses "Loan Product.Name"; the tLoanProduct component is "Product Name".
- **Min Credit Score**: the text says no rule matches "when DTI is greater than 95%", but the DTI ranges stop at 45 (95 is the LTV limit).
- **Routing description**: "Bureau data. Credit Score" should be Bureau data.CreditScore.
- **12.1.3.2.1**: "Post-bureau risk score decision" should be "Post-bureau risk category".
- **Allowed answers vs. tables**: mixed case ("Full", "High Risk", "Refer for Adjudication") in the allowed answers, upper case ("FULL", "HIGH", "REFER") in the tables; Yes/No vs. true/false for affordability.
- **Wrong references**: "a collection of type tLoanInfoRow (Figure ...)" points to Loan Products instead of Type tLoanInfoTable; "the first four context entries (Figure ...)" points to Eligibility (bottom) instead of (top); "clauses 0 and ..." in Executing the Decision Model has a broken reference.
- **Typos**: "Post- bureau", "Pre- bureau" (fixed in the Markdown), "Prebureau", "debt-toincome", "alterative", "How this should this applicant".

## Clause 10 (FEEL)

- **Built-in functions (10.3.4)**:
  - round half down: the description says "rounding mode round up"; it should say "round half down".
  - The example `stddev( [ ] ) = null` is in the row of mode; it belongs to stddev.
  - decimal uses "number¹" for the scale, floor to round half down plain "number1"; the footnote marker should be the same.
  - Range functions: `before( 1, (1.10] )` should read `(1..10]`; the examples also have stray spaces in `[1..1 0]`, `[1.. 11)`, `(5. .8]`, `(1. .5]` and in `range 1 .end`.
- **Properties (10.3.2.x)**: seconds: "The normalized minutes component"; should be seconds.
- **Semantics of division (10.3.2.x)**: days and time duration / number: `valuedtd ¹(valuedtd(e₁) * value(e₂))`, which should be `valuedtd⁻¹(valuedtd(e₁) / value(e₂))`; elsewhere "valuedtj¹" for `valuedtd⁻¹`, and several inverse functions with a subscript "₋₁" instead of the superscript "⁻¹".
- **Semantics of for (rule 44)**: `FEEL(e, si, ...` probably should be `FEEL(e, s'')`.
- **Value functions**: 1.7 writes them with subscripts (value_t, value_dt, value_dtd, value_ymd); the Markdown writes valuet, valuedt, valuedtd, valueymd.
- **10.5 (Filter metamodel)**: "Table 90 presents the additional attributes and model associations of the Filter element"; Table 90 is the ChildExpression table, Filter is Table 91. The Markdown refers to the Filter table (fixed in the Markdown).
- **10.5 (ContextEntry metamodel)**: the caption of Table 85 reads "ContexEntry attributes and model associations" (typo for ContextEntry). Kept in the Markdown.
Stray spaces inside FEEL examples (from the Word source; kept in the Markdown):
`number("1.000.000,01 ", ". ", ",")`, `"\ U01F4 0E"` (for `"\U01F40E"`), `date("2017-01-01 ")`, `>= @"201 9-01-01"`, `not(e 1= e2)`, `every n 1 in e 1, ...`, `range 1 .end` / `range 1 .start` throughout the range function definitions, `time("1 1:00:00Z")`, `decimal(2. 5, 0)`, `modulo(10. 1, 4.5)`, `before( 1, (1.10] )`, `after( [1..1 0], ...)`, `overlaps( [1..5), (5. .8] )`, `get value(..., "key1 ")`, `"java.lang.Math "`, `S ₁` in the context types.

Wrong content:
- `context(k1:T1, ..., kₙ:Tₙ>` should be `context<`.
- `List<T>` with a capital L in Type conversions.
- `[j₁j₂]` lacks a comma.
- `date and time("2012-0307Z")` is a malformed date.
- `function(x:Employee1 ) ->Employee1` is not FEEL syntax.
- The mode row of the built-in functions has `stddev( [ ] ) = null` instead of mode.
- `Substring before(...)` and `Some ch in ...` capitalize keywords.
- `sum (credit history[...].weight` lacks a `)`.
- The context in "Execution Semantics of Decision Services" has no closing brace.
- The last applicability cell of "Semantics of decision table syntax" ends mid-sentence ("uses the special").
- `number("1,000.0", " ,", ".")` has the grouping separator `" ,"`.
- "funcion" for function (boxed function meaning, twice; decision service function F).

Structure:
- "Examples of equivalence and conformance relations" repeats its header row before the last row.
- "Semantics of range functions" is split into two tables; the second has no caption.
## Clause 14 and Annexes

- **14 (DMN DI class diagrams)**: "DC::Dimens ion" (stray space) in the DMNShape attributes. Kept.
- **Annex A**: "Annex A..3 above" (doubled period, broken reference). Kept.


## Found in the visual review of the tables

- **Spaced tokens** (visible spaces in 1.7, kept): cardinalities `[0.. 1]`, `[0. .*]` and intervals `[1. .7]`, `[0. .60)`, `[0.. 11]` in attribute and property tables; `[1..1 0]`, `[1.. 11)`, `(5. .8]`, `(1. .5]`, `range 1 .end` in the range function examples; "Decis ionTableOrientation", "express ionLanguage"; the date literal `@"201 9-01-01"`.
- **Header rows inside table bodies** (kept): "type1 | type2 | equivalent to | conforms to" in "Examples of equivalence and conformance relations"; "name | type(name) | description" in "Specific semantics of date, time and duration properties"; "e | type(e)" in "Examples of types of domain elements". Possibly leftovers of page breaks in an earlier edition.
- **14 (DMN DI)**: "can be rendered.Measurement UnitAs per OMG DD": a heading "Measurement Unit" run into the text. Kept.
- **Table 8.22 (Examples of decision tables)** and **Table A.1 (BPMN tasks)** are screenshots of tables, too small to read in print; candidates for real tables.
