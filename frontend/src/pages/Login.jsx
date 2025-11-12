import React, {useState} from 'react'
import axios from 'axios'
import { useNavigate } from 'react-router-dom'
const API = 'http://localhost:8000/api/'

export default function Login(){
  const [username,setUsername]=useState(''); const [password,setPassword]=useState('');
  const nav = useNavigate()
  const submit=async e=>{
    e.preventDefault()
    try{
      const res = await axios.post(API+'token/', {username,password})
      localStorage.setItem('token', res.data.access)
      nav('/hq')
    }catch(e){ alert('Login failed') }
  }
  return (
    <div style={{padding:20}}>
      <h2>Login</h2>
      <form onSubmit={submit}>
        <input placeholder="username" value={username} onChange={e=>setUsername(e.target.value)} /><br/>
        <input placeholder="password" type="password" value={password} onChange={e=>setPassword(e.target.value)} /><br/>
        <button type="submit">Login</button>
        <p>Use <strong>hq_admin/hqpass</strong> (seed) or district accounts (district_01...)</p>
      </form>
    </div>
  )
}
