--[[
specification.lua: DMN's own filter (the hook of mdsa-omg-core, which runs it
after pandoc-crossref and before tables.lua).

Notation: DMN decision tables and boxed expressions are HTML tables in the
notation of DMN 8.2 and 10.2.1 (class dmn-decision-table or
dmn-boxed-expression), as described in the guide (guide/10_Tables.md,
"Specification-specific table styles"); this filter adds the tabularray
settings of the notation (see guide/specification.lua for the details). DMN
also has cells of class optional (inverse, in the schematic layouts),
highlight and invalid (in illustrations), and in boxed expressions rows of
class double-line (a double line above the row, as between list items).

FEEL: inline code is FEEL, highlighted with the listings language FEEL
(_Specification_AuthorSettings.tex), unless it starts with "<" (XML) or has a
class; so is a code block of language feel. Inline code in headings and
captions is not highlighted (listings cannot be used there).
]]

local COLOR = { input = 'dmninput', output = 'dmnoutput', annotation = 'dmnannotation', name = 'dmnname' }
local KINDS = { 'input', 'output', 'annotation', 'hit-policy' }

-- Natural column widths while the table fits the text width (about 95
-- characters); wider tables get the column widths
-- that tables.lua computes, and wrap their cells, as in DMN Figure 8-19
local FITS = 95

-- All rows (header rows first) and their cells with row and column, taking
-- merged cells into account; owner[r][c] is the cell covering row r, column c
local function grid(tbl)
  local rows = {}
  for _, r in ipairs(tbl.head.rows) do table.insert(rows, r) end
  for _, b in ipairs(tbl.bodies) do
    for _, r in ipairs(b.head) do table.insert(rows, r) end
    for _, r in ipairs(b.body) do table.insert(rows, r) end
  end
  for _, r in ipairs(tbl.foot.rows) do table.insert(rows, r) end
  local cells, owner = {}, {}
  for r = 1, #rows do owner[r] = owner[r] or {} end
  for r, row in ipairs(rows) do
    local c = 1
    for _, cell in ipairs(row.cells) do
      while owner[r][c] do c = c + 1 end
      local p = { row = r, col = c, cell = cell, last_col = c + cell.col_span - 1, last_row = r + cell.row_span - 1 }
      table.insert(cells, p)
      for dr = 0, cell.row_span - 1 do
        owner[r + dr] = owner[r + dr] or {}
        for dc = 0, cell.col_span - 1 do owner[r + dr][c + dc] = p end
      end
      c = c + cell.col_span
    end
  end
  return rows, cells, owner
end

local function kind(classes)
  for _, k in ipairs(KINDS) do
    if classes:includes(k) then return k end
  end
end

local function double_vline(j, from)
  return ('vline{%d}={1}{%d-Z}{solid}, vline{%d}={2}{%d-Z}{solid}'):format(j, from, j, from)
end

local function double_hline(i)
  return ('hline{%d}={1}{-}{solid}, hline{%d}={2}{-}{solid}'):format(i, i)
end

local function shade(inner, p, color)
  table.insert(inner, ('cell{%d}{%d}={bg=%s}'):format(p.row, p.col, color))
end

-- Column widths: natural while the table fits, else computed by tables.lua.
-- align[i] is l or c; the hit policy column (hit) gets a little room.
local function column_widths(tbl, cells, n, align, hit)
  local len = {}
  for i = 1, n do len[i] = 2 end
  for _, p in ipairs(cells) do
    if p.cell.col_span == 1 then
      len[p.col] = math.max(len[p.col], utf8.len(pandoc.utils.stringify(p.cell.contents)) or 0)
    end
  end
  local total = 0
  for i = 1, n do total = total + len[i] + 3 end
  if total <= FITS then
    local colspec = {}
    for i = 1, n do colspec[i] = i == hit and 'Q[c,wd=1.2em]' or ('Q[' .. align[i] .. ']') end
    tbl.attributes['tblr-colspec'] = table.concat(colspec)
  else
    for i = 1, n do
      tbl.colspecs[i] = { align[i] == 'l' and pandoc.AlignLeft or pandoc.AlignCenter, tbl.colspecs[i][2] }
    end
  end
end

-- The name box: the first header row, with a single cell spanning the table.
-- Returns the first row after it.
local function name_box(tbl, n, inner)
  local first = tbl.head.rows[1]
  if first and #first.cells == 1 and first.cells[1].col_span == n then
    table.insert(inner, 'cell{1}{1}={halign=l, font=\\bfseries}')
    return 2
  end
  return 1
end

-- Rules as rows: the <colgroup> marks the columns
local function rules_as_rows(tbl, cells, n, nhead, first, inner)
  local groups = {}
  for g in (tbl.attributes['columns'] or ''):gmatch('%S+') do table.insert(groups, g) end
  local hit
  for i = 1, n - 1 do
    local a, b = groups[i], groups[i + 1]
    if (a == 'input' and (b == 'output' or b == 'annotation')) or (a == 'output' and b == 'annotation') then
      table.insert(inner, double_vline(i + 1, first))
    end
  end
  table.insert(inner, double_hline(nhead + 1))
  for _, p in ipairs(cells) do
    local g = groups[p.col]
    if p.row >= first and p.row <= nhead then
      if COLOR[g] and not p.cell.classes:includes('values') then
        shade(inner, p, COLOR[g])
      elseif g == 'hit-policy' and p.row == first then
        table.insert(inner, ('cell{%d}{%d}={valign=h}'):format(p.row, p.col))
      end
    end
  end
  local align = {}
  for i = 1, n do
    align[i] = groups[i] == 'annotation' and 'l' or 'c'
    if groups[i] == 'hit-policy' then hit = i end
  end
  return align, hit
end

-- Rules as columns: the classes of the rows mark them
local function rules_as_columns(rows, cells, n, first, inner)
  local k = 1 -- the last column of clauses and allowed values
  local firsts = {}
  for _, p in ipairs(cells) do
    local kd = kind(rows[p.row].attr.classes)
    if kd == 'input' or kd == 'output' or kd == 'annotation' then
      if not firsts[p.row] or p.cell.classes:includes('values') then
        firsts[p.row] = true
        k = math.max(k, p.last_col)
      end
    end
  end
  table.insert(inner, double_vline(k + 1, first))
  local before
  for r = first, #rows do
    local kd = kind(rows[r].attr.classes)
    if (before == 'input' and (kd == 'output' or kd == 'annotation')) or (before == 'output' and kd == 'annotation') then
      table.insert(inner, double_hline(r))
    end
    before = kd
  end
  for _, p in ipairs(cells) do
    local kd = kind(rows[p.row].attr.classes)
    if COLOR[kd] and p.col <= k and not p.cell.classes:includes('values') then shade(inner, p, COLOR[kd]) end
  end
  local align = {}
  for i = 1, n do align[i] = 'c' end
  return align
end

-- Crosstab: the output label, first in the header, is as wide as the row
-- headers
local function crosstab(tbl, cells, n, nhead, first, inner)
  local label = tbl.head.rows[first] and tbl.head.rows[first].cells[1]
  local k = label and label.col_span or 1
  table.insert(inner, double_vline(k + 1, first))
  table.insert(inner, double_hline(nhead + 1))
  for _, p in ipairs(cells) do
    local kd = kind(p.cell.classes)
    if COLOR[kd] then
      shade(inner, p, COLOR[kd])
    elseif p.row > nhead and p.col > k then
      shade(inner, p, COLOR.output)
    end
  end
  local align = {}
  for i = 1, n do align[i] = 'c' end
  return align
end

local function decision_table(tbl)
  local rows, cells = grid(tbl)
  local n, nhead = #tbl.colspecs, #tbl.head.rows
  local inner = { -- the text font of tables; clause headers not bold, as in the notation
    ('row{1-%d}={font=\\normalfont}'):format(math.max(nhead, 1)),
    -- vertical lines run through the gap of the double line below the clauses
    'vlines={abovepos=1, belowpos=1}' }
  local first = name_box(tbl, n, inner)
  local align, hit
  if tbl.classes:includes('crosstab') then
    align = crosstab(tbl, cells, n, nhead, first, inner)
  elseif tbl.attributes['columns'] then
    align, hit = rules_as_rows(tbl, cells, n, nhead, first, inner)
  else
    align = rules_as_columns(rows, cells, n, first, inner)
  end
  tbl.attributes['tblr-inner'] = table.concat(inner, ',\n  ')
  column_widths(tbl, cells, n, align, hit)
  return tbl
end

-- Line segments of a boxed expression: a line between two different cells, or
-- on the edge of the table, unless both sides are whitespace (gap cells or
-- outside the table). A gap across the whole width (between the entries of a
-- vertical context) keeps the line on its left, a gap across the whole height
-- (in a horizontal context) the line on its top; other gaps (a jagged edge) have
-- no lines of their own.
local function boxed_lines(rows, owner, n)
  local R = #rows
  local function real(p) return p ~= nil and not p.cell.classes:includes('gap') end
  local function across_width(p) return p and p.col == 1 and p.last_col == n end
  local function across_height(p) return p and p.last_row == R and (p.row == 1 or not real(owner[p.row - 1][p.col])) end
  local segments = {}
  local function add(kind_, i, from, to)
    -- vertical lines run through the gap of a double line (abovepos, belowpos)
    local style = kind_ == 'vline' and 'solid, abovepos=1, belowpos=1' or 'solid'
    table.insert(segments, ('%s{%d}={1}{%d-%d}{%s}'):format(kind_, i, from, to, style))
    -- a row of class double-line has a double line above it (e.g. between the
    -- items of a boxed list, Figure 10-12)
    if kind_ == 'hline' and rows[i] and rows[i].attr.classes:includes('double-line') then
      table.insert(segments, ('%s{%d}={2}{%d-%d}{solid}'):format(kind_, i, from, to))
    end
  end
  for i = 1, R + 1 do -- hline i is above row i
    local start
    for c = 1, n + 1 do
      local a, b = owner[i - 1] and owner[i - 1][c], owner[i] and owner[i][c]
      local draw = c <= n and a ~= b and (real(a) or real(b) or (a == nil and across_height(b)))
      if draw and not start then start = c end
      if not draw and start then add('hline', i, start, c - 1); start = nil end
    end
  end
  for j = 1, n + 1 do -- vline j is left of column j
    local start
    for r = 1, R + 1 do
      local a, b = owner[r] and owner[r][j - 1], owner[r] and owner[r][j]
      local draw = r <= R and a ~= b and (real(a) or real(b) or (a == nil and across_width(b)))
      if draw and not start then start = r end
      if not draw and start then add('vline', j, start, r - 1); start = nil end
    end
  end
  return table.concat(segments, ',\n  ')
end

local function boxed_expression(tbl)
  local rows, cells, owner = grid(tbl)
  local n, nhead = #tbl.colspecs, #tbl.head.rows
  local inner = { -- the text font of tables; clause headers not bold, as in the notation
    ('row{1-%d}={font=\\normalfont}'):format(math.max(nhead, 1)) }
  name_box(tbl, n, inner)
  for _, p in ipairs(cells) do
    local kd = p.cell.classes:includes('name') and 'name' or kind(p.cell.classes)
    if COLOR[kd] then shade(inner, p, COLOR[kd]) end
  end
  tbl.attributes['tblr-lines'] = boxed_lines(rows, owner, n)
  tbl.attributes['tblr-inner'] = table.concat(inner, ',\n  ')
  local align = {}
  for i = 1, n do align[i] = 'l' end
  column_widths(tbl, cells, n, align)
  return tbl
end

-- Cells of class optional are drawn in inverse, as the optional cells of the
-- schematic layouts (Figures 8-5, 8-7, 8-12); highlight and invalid mark cells
-- in illustrations (merged input entry cells allowed and not allowed, Figures
-- 8-15, 8-16)
local MARK = { optional = 'bg=dmnoptional, fg=white', highlight = 'bg=dmnhighlight', invalid = 'bg=dmninvalid' }

local function marks(tbl)
  local _, cells = grid(tbl)
  local inner = {}
  for _, p in ipairs(cells) do
    for class, style in pairs(MARK) do
      if p.cell.classes:includes(class) then
        table.insert(inner, ('cell{%d}{%d}={%s}'):format(p.row, p.col, style))
      end
    end
  end
  if #inner > 0 then
    tbl.attributes['tblr-inner'] = (tbl.attributes['tblr-inner'] or '') .. ',\n  ' .. table.concat(inner, ',\n  ')
  end
  return tbl
end

local function notation(tbl)
  if tbl.classes:includes('dmn-decision-table') then return decision_table(tbl) end
  if tbl.classes:includes('dmn-boxed-expression') then return boxed_expression(tbl) end
end


-- FEEL names with spaces: listings reads code word by word and would print
-- "and" in "date and time" as a keyword. These names (the built-in functions
-- and types of FEEL that have spaces) are enclosed in invisible delimiters of
-- the listings language FEEL (_Specification_AuthorSettings.tex), which print
-- them without keywords inside: the types like date and time (@[ ]@, italic),
-- the functions like other functions (@< >@, plain). Not in string literals.
local FEEL_TYPES = { 'years and months duration', 'days and time duration', 'date and time' }
local FEEL_NAMES = {
  'round half down', 'round half up', 'overlaps before', 'overlaps after',
  'substring before', 'substring after', 'distinct values', 'month of year',
  'insert before', 'insert after', 'list contains', 'list replace', 'context merge',
  'string length', 'week of year', 'day of year', 'day of week', 'context put',
  'get entries', 'string join', 'finished by', 'started by', 'starts with',
  'ends with', 'upper case', 'lower case', 'round down', 'get value', 'round up',
  'index of', 'met by',
}

local function feel_names(code)
  local function mark(text)
    for _, names in ipairs({ { FEEL_TYPES, '@[', ']@' }, { FEEL_NAMES, '@<', '>@' } }) do
      for _, name in ipairs(names[1]) do
        local pattern = '%f[%w]' .. name:gsub(' ', '%%s+') .. '%f[%W]'
        text = text:gsub(pattern, function(m) return names[2] .. m .. names[3] end)
      end
    end
    return text
  end
  -- string literals ("...", with backslash escapes) stay as they are
  local out, i = {}, 1
  while i <= #code do
    local q = code:find('"', i, true)
    if not q then
      table.insert(out, mark(code:sub(i)))
      break
    end
    table.insert(out, mark(code:sub(i, q - 1)))
    local j = q + 1
    while j <= #code and code:sub(j, j) ~= '"' do
      j = j + (code:sub(j, j) == '\\' and 2 or 1)
    end
    table.insert(out, code:sub(q, j))
    i = j + 1
  end
  return table.concat(out)
end

-- FEEL code: inline code (unless XML or with a class) and ```feel blocks.
-- pandoc writes inline code (escaping and delimiters) only with a language it
-- knows, so it is written as Ada and the language is then replaced by FEEL.
local function feel_code(el)
  if #el.classes == 0 and not el.text:match('^%s*<') then
    local code = pandoc.Code(feel_names(el.text), pandoc.Attr('', { 'ada' }))
    local tex = pandoc.write(pandoc.Pandoc({ pandoc.Plain({ code }) }), 'latex', PANDOC_WRITER_OPTIONS)
    tex = tex:gsub('%s+$', '')
    local replaced, n = tex:gsub('language=Ada', 'language=FEEL', 1)
    if n == 1 then return pandoc.RawInline('latex', replaced) end
  end
end

local function feel_block(el)
  if el.classes:includes('feel') then
    return pandoc.RawBlock('latex', '\\begin{lstlisting}[language=FEEL]\n' .. feel_names(el.text) .. '\n\\end{lstlisting}')
  end
end

-- Underlined code (the range parts in "FEEL range comparisons"): pandoc writes
-- underlining with soul's \ul, which cannot contain code; \underline can
local function underline(el)
  if FORMAT:match('latex') then
    local inner = pandoc.Inlines(el.content):walk({ Code = feel_code })
    local out = pandoc.Inlines({ pandoc.RawInline('latex', '\\underline{') })
    out:extend(inner)
    out:insert(pandoc.RawInline('latex', '}'))
    return out
  end
end

-- not in headings and captions
local feel = { traverse = 'topdown', Code = feel_code, CodeBlock = feel_block, Underline = underline }
feel.Header = function(h) return h, false end
feel.Figure = function(f) return f, false end
feel.Table = function(t)
  local caption = t.caption
  t.caption = pandoc.Caption()
  t = t:walk(feel)
  t.caption = caption
  return t, false
end

function Pandoc(doc)
  doc = doc:walk{ Table = function(t)
    if t.classes:includes('dmn-decision-table') or t.classes:includes('dmn-boxed-expression') then
      return marks(notation(t))
    end
  end }
  return doc:walk(feel)
end
