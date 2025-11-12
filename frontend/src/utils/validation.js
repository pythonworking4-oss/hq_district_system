export function validateRowsAgainstSchema(schema, rows){
  const cols = schema.columns || []
  const errors = []
  rows.forEach((row, ri) => {
    cols.forEach(col => {
      const fld = col.field
      const ctype = col.type || 'text'
      const val = row[fld]
      if(col.required && (val === undefined || val === null || String(val).trim()==='')){
        errors.push({row:ri+1, field: fld, message: `${fld} is required`})
        return
      }
      if(val === undefined || val === null || String(val).trim()==='') return
      if(ctype==='number'){
        if(isNaN(Number(val))) errors.push({row:ri+1, field: fld, message: `${fld} must be a number`})
      } else if(ctype==='date'){
        if(!/^\d{4}-\d{2}-\d{2}$/.test(String(val))) errors.push({row:ri+1, field: fld, message: `${fld} must be YYYY-MM-DD`})
      } else if(ctype==='dropdown'){
        const options = col.options || []
        if(options.length && !options.includes(val)) errors.push({row:ri+1, field: fld, message: `${fld} value ${val} not in ${options}`})
      }
    })
  })
  return errors
}
