import React, {useEffect, useState} from 'react'
import axios from 'axios'
import { AgGridReact } from 'ag-grid-react'
import 'ag-grid-community/styles/ag-grid.css';
import 'ag-grid-community/styles/ag-theme-alpine.css';
import { validateRowsAgainstSchema } from '../utils/validation'

const API = 'http://localhost:8000/api/'

export default function DistrictSubmit(){
  const token = localStorage.getItem('token')
  const [me,setMe]=useState(null)
  const [tasks,setTasks]=useState([])
  const [selectedTask,setSelectedTask]=useState(null)
  const [rowData,setRowData]=useState([])
  const [columnDefs,setColumnDefs]=useState([])
  const [errors,setErrors]=useState([])

  useEffect(()=>{
    if(!token) return
    axios.get(API+'me/', {headers:{Authorization:`Bearer ${token}`}}).then(r=>setMe(r.data)).catch(()=>{})
    axios.get(API+'tasks/', {headers:{Authorization:`Bearer ${token}`}}).then(r=>setTasks(r.data))
  },[token])

  const loadTask = async (t)=> {
    setSelectedTask(t)
    const schema = t.schema || {}
    setColumnDefs((schema.columns||[]).map(c=>({field:c.field, headerName:c.headerName||c.field, editable:!!c.editable})))
    const rows = JSON.parse(JSON.stringify(schema.rows || []))
    setRowData(rows)
    const errs = validateRowsAgainstSchema(schema, rows)
    setErrors(errs)
  }

  const onCellChanged = (e)=>{
    const rows = rowData.slice()
    // validation
    const errs = validateRowsAgainstSchema(selectedTask.schema, rows)
    setErrors(errs)
  }

  const submit = async ()=>{
    if(errors.length) { alert('Fix errors before submit'); return }
    if(!me || !me.district_code){
      alert('No district associated with this user. Cannot submit.')
      return
    }
    const payload = {task: selectedTask.id, district_code: me.district_code, data: rowData}
    try{
      await axios.post(API+'submissions/submit/', payload, {headers:{Authorization:`Bearer ${token}`}})
      alert('Submitted')
    }catch(e){ alert('Submit failed: '+ (e.response?.data?.detail || e.message)) }
  }

  if(!token) return <div>Please login</div>
  return (
    <div style={{padding:20}}>
      <h2>District Submission</h2>
      <p>Logged in as: {me?.username} (District: {me?.district_code})</p>
      <h3>Active Tasks</h3>
      <ul>{tasks.map(t=> <li key={t.id}><button onClick={()=>loadTask(t)}>{t.title}</button></li>)}</ul>
      {selectedTask && (
        <div>
          <h3>Filling: {selectedTask.title}</h3>
          <div className="ag-theme-alpine" style={{height:300,width:800}}>
            <AgGridReact rowData={rowData} columnDefs={columnDefs} onCellValueChanged={onCellChanged} />
          </div>
          {errors.length>0 && <div style={{color:'red'}}><h4>Validation Errors</h4><ul>{errors.map((e,i)=><li key={i}>{e.message}</li>)}</ul></div>}
          <button onClick={submit} disabled={errors.length>0}>Submit</button>
        </div>
      )}
    </div>
  )
}
