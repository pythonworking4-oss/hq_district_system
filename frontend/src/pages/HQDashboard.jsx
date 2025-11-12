import React, {useEffect, useState} from 'react'
import axios from 'axios'
import { Link } from 'react-router-dom'

const API = 'http://localhost:8000/api/'

export default function HQDashboard(){
  const token = localStorage.getItem('token')
  const [tasks,setTasks]=useState([])
  const [wsMsgs,setWsMsgs]=useState([])

  useEffect(()=>{
    if(!token) return
    axios.get(API+'tasks/', {headers:{Authorization:`Bearer ${token}`}}).then(r=>setTasks(r.data))
    const ws = new WebSocket('ws://localhost:8000/ws/notifications/')
    ws.onmessage = e=>{
      try{
        const msg = JSON.parse(e.data)
        setWsMsgs(prev=>[msg].concat(prev).slice(0,20))
        axios.get(API+'tasks/', {headers:{Authorization:`Bearer ${token}`}}).then(r=>setTasks(r.data))
      }catch(err){}
    }
    const ws2 = new WebSocket('ws://localhost:8000/ws/task-status/')
    ws2.onmessage = e=>{
      try{
        const msg = JSON.parse(e.data)
        // handle task status updates if needed
        axios.get(API+'tasks/', {headers:{Authorization:`Bearer ${token}`}}).then(r=>setTasks(r.data))
      }catch(err){}
    }
    return ()=> { ws.close(); ws2.close() }
  },[token])

  const markComplete = async (taskId) => {
    try{
      await axios.post(API+`tasks/${taskId}/mark_complete/`, {}, {headers:{Authorization:`Bearer ${token}`}})
      alert('Marked completed')
      const r = await axios.get(API+'tasks/', {headers:{Authorization:`Bearer ${token}`}})
      setTasks(r.data)
    }catch(e){ alert('Cannot mark complete: '+ (e.response?.data?.detail || e.message)) }
  }

  const viewSubmissions = async (taskId) => {
    const r = await axios.get(API+`tasks/${taskId}/submissions/`, {headers:{Authorization:`Bearer ${token}`}})
    alert(JSON.stringify(r.data,null,2))
  }

  if(!token) return <div>Please login</div>
  return (
    <div style={{padding:20}}>
      <h1>HQ Dashboard</h1>
      <Link to="/hq/builder">Create Task (Builder)</Link> | <Link to="/admin">Admin Panel</Link>
      <h2>Tasks</h2>
      <table border="1" cellPadding="6">
        <thead><tr><th>Title</th><th>Status</th><th>Submitted</th><th>Actions</th></tr></thead>
        <tbody>
          {tasks.map(t=> (
            <tr key={t.id}>
              <td>{t.title}</td>
              <td>{t.status}</td>
              <td>{t.submissions_count || 0} / (Total districts)</td>
              <td>
                <button onClick={()=>viewSubmissions(t.id)}>View</button>
                {t.status!=='completed' && <button onClick={()=>markComplete(t.id)}>Mark Completed</button>}
                <a href={API+`tasks/${t.id}/export_xlsx/`} style={{marginLeft:10}}>Export XLSX</a>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <h3>Recent WS Events</h3>
      <pre style={{maxHeight:200,overflow:'auto',background:'#f8f8f8',padding:10}}>
        {JSON.stringify(wsMsgs,null,2)}
      </pre>
    </div>
  )
}
