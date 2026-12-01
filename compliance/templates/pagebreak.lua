-- "\newpage" on its own line becomes a Word page break.
function RawBlock(el)
  if (el.format == "tex" or el.format == "latex") and el.text:match("^%s*\\newpage%s*$") then
    return pandoc.RawBlock("openxml", '<w:p><w:r><w:br w:type="page"/></w:r></w:p>')
  end
end
