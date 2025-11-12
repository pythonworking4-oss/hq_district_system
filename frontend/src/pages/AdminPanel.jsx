import React, {useEffect, useState} from 'react'
import axios from 'axios'

const API = 'http://localhost:8000/api/'

export default function AdminPanel(){
  const token = localStorage.getItem('token')
  const [users,setUsers] = useState([])
  const [username,setUsername] = useState('')
  const [email,setEmail] = useState('')
  const [password,setPassword] = useState('')
  const [group,setGroup] = useState('district')
  const [districtCode,setDistrictCode] = useState('district_01')

  const loadUsers = async ()=>{
    const r = await axios.get(API+'admin/users/', {headers:{Authorization:`Bearer ${token}`}})
    setUsers(r.data)
  }

  useEffect(()=>{
    if(!token) return
    loadUsers().catch(()=>{})
  },[])

  const createUser = async ()=>{
    await axios.post(API+'admin/users/', {username,email,password,group}, {headers:{Authorization:`Bearer ${token}`}})
    alert('Created')
    loadUsers()
  }

  const reassign = async (u)=>{
    await axios.post(API+'admin/users/reassign/', {username:u, district_code: districtCode}, {headers:{Authorization:`Bearer ${token}`}})
    alert('Reassigned')
    loadUsers()
  }

  const resetPwd = async (u)=>{
    const pwd = prompt('New password for '+u, 'districtpass')
    if(!pwd) return
    await axios.post(API+'admin/users/reset_password/', {username:u, password:pwd}, {headers:{Authorization:`Bearer ${token}`}})
    alert('Password reset')
  }

  const deleteUser = async (u)=>{
    if(!confirm('Delete user '+u+' ?')) return
    await axios.post(API+'admin/users/delete_user/', {username:u}, {headers:{Authorization:`Bearer ${token}`}})
    alert('Deleted')
    loadUsers()
  }

  return (
    <div style={{padding:20}}>
      <h2>Admin Panel</h2>
      <h3>Create User</h3>
      <input placeholder="username" value={username} onChange={e=>setUsername(e.target.value)} />
      <input placeholder="email" value={email} onChange={e=>setEmail(e.target.value)} />
      <input placeholder="password" value={password} onChange={e=>setPassword(e.target.value)} />
      <select value={group} onChange={e=>setGroup(e.target.value)}>
        <option value="district">district</option>
        <option value="hq">hq</option>
      </select>
      <button onClick={createUser}>Create</button>
      <h3>Reassign / Reset / Delete</h3>
      <input placeholder="district_code" value={districtCode} onChange={e=>setDistrictCode(e.target.value)} />
      <ul>{users.map(u=> <li key={u.id}>{u.username} - {u.email} - <button onClick={()=>reassign(u.username)}>Reassign</button> <button onClick={()=>resetPwd(u.username)}>Reset</button> <button onClick={()=>deleteUser(u.username)}>Delete</button></li>)}</ul>
    </div>
  )
}
