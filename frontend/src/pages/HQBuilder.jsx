import React, {useState} from 'react'
import axios from 'axios'
const API = 'http://localhost:8000/api/'

function ColumnEditor({col, idx, onChange, onRemove}){
  return (
    <div style={{border:'1px solid #ddd', padding:10, marginBottom:8}}>
      <label>Field: <input value={col.field} onChange={e=>onChange(idx, {...col, field:e.target.value})} /></label><br/>
      <label>Header: <input value={col.headerName} onChange={e=>onChange(idx, {...col, headerName:e.target.value})} /></label><br/>
      <label>Type:
        <select value={col.type||'text'} onChange={e=>onChange(idx, {...col, type:e.target.value})}>
          <option value="text">Text</option>
          <option value="number">Number</option>
          <option value="date">Date (YYYY-MM-DD)</option>
          <option value="dropdown">Dropdown</option>
        </select>
      </label><br/>
      <label>Required: <input type="checkbox" checked={!!col.required} onChange={e=>onChange(idx, {...col, required:e.target.checked})} /></label><br/>
      {col.type==='dropdown' && (
        <label>Options (comma separated): <input value={(col.options||[]).join(',')} onChange={e=>onChange(idx, {...col, options: e.target.value.split(',').map(s=>s.trim())})} /></label>
      )}
      <br/><button onClick={()=>onRemove(idx)}>Remove Column</button>
    </div>
  )
}

export default function HQBuilder(){
  const token = localStorage.getItem('token')
  const [title,setTitle]=useState('New Task')
  const [columns,setColumns]=useState([
    {field:'year', headerName:'Year', type:'text', editable:false},
    {field:'crime_reported', headerName:'Crime Reported', type:'number', editable:true},
  ])
  const [rows,setRows]=useState([{year:2024},{year:2025}])

  const addColumn = ()=> setColumns([...columns, {field:'col_'+(columns.length+1), headerName:'Col', type:'text'}])
  const updateColumn = (i, col) => { const c = [...columns]; c[i]=col; setColumns(c) }
  const removeColumn = (i) => { const c=[...columns]; c.splice(i,1); setColumns(c) }

  const save=async ()=>{
    const schema = {columns: columns.map(c=>({field:c.field, headerName:c.headerName, type:c.type, required:!!c.required, options:c.options||[]})), rows}
    const payload = {title, schema, status:'published'}
    await axios.post(API+'tasks/', payload, {headers:{Authorization:`Bearer ${token}`}})
    alert('Task created')
  }

  return (
    <div style={{padding:20}}>
      <h2>HQ Task Builder</h2>
      <label>Title: <input value={title} onChange={e=>setTitle(e.target.value)} /></label>
      <h3>Columns</h3>
      {columns.map((col, idx)=> <ColumnEditor key={idx} col={col} idx={idx} onChange={updateColumn} onRemove={removeColumn} />)}
      <button onClick={addColumn}>Add Column</button>
      <h3>Rows (JSON)</h3>
      <textarea rows={6} cols={80} value={JSON.stringify(rows,null,2)} onChange={e=>setRows(JSON.parse(e.target.value))} />
      <br/><button onClick={save}>Save & Publish Task</button>
    </div>
  )
}
