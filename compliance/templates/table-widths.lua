-- Column widths from content, for every table: each column gets at least its longest word (so identifiers such as
-- "NFR-16" or "T07" never break across lines), capped so a long path cannot take the page, and the rest of the page
-- width is shared in proportion to how much text each column holds. Pipe tables otherwise take their widths from the
-- number of dashes under the header, which the authors did not set with this in mind.
local CHARS_PER_LINE = 90    -- 10 pt Arial characters across an A4 page with 2 cm margins, allowing for bold text
local MAX_MIN_CHARS = 28     -- a column's minimum is never more than this many characters wide

local function rows_of(tbl)
  local rows = {}
  for _, r in ipairs(tbl.head.rows) do table.insert(rows, r) end
  for _, body in ipairs(tbl.bodies) do
    for _, r in ipairs(body.head) do table.insert(rows, r) end
    for _, r in ipairs(body.body) do table.insert(rows, r) end
  end
  for _, r in ipairs(tbl.foot.rows) do table.insert(rows, r) end
  return rows
end

local function length(text)
  return utf8.len(text) or #text
end

function Table(tbl)
  local n = #tbl.colspecs
  if n < 2 then return nil end
  local longest, total = {}, {}
  for i = 1, n do longest[i] = 3; total[i] = 1 end
  for _, row in ipairs(rows_of(tbl)) do
    local col = 1
    for _, cell in ipairs(row.cells) do
      local span = cell.col_span or 1
      if span == 1 and col <= n then
        local text = pandoc.utils.stringify(cell.contents)
        total[col] = total[col] + length(text)
        for word in text:gmatch("%S+") do
          local w = length(word)
          if w > longest[col] then longest[col] = w end
        end
      end
      col = col + span
    end
  end
  local mins, weights, minsum, wsum = {}, {}, 0, 0
  for i = 1, n do
    mins[i] = (math.min(longest[i], MAX_MIN_CHARS) + 4) / CHARS_PER_LINE   -- + cell padding
    weights[i] = math.sqrt(total[i])
    minsum = minsum + mins[i]
    wsum = wsum + weights[i]
  end
  local widths = {}
  for i = 1, n do
    if minsum >= 1 then
      widths[i] = mins[i] / minsum
    else
      widths[i] = mins[i] + (1 - minsum) * weights[i] / wsum
    end
  end
  for i = 1, n do
    tbl.colspecs[i] = { tbl.colspecs[i][1], widths[i] }
  end
  return tbl
end
