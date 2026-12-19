import React, { useState } from 'react';
import Header from '../Header/Header';
import './Register.css';

export default function Register() {
  const [form, setForm] = useState({userName:'', firstName:'', lastName:'', email:'', password:''});
  const [message, setMessage] = useState('');
  const [error, setError] = useState(false);
  const update = e => setForm({...form, [e.target.name]: e.target.value});
  const submit = async e => {
    e.preventDefault(); setMessage(''); setError(false);
    try {
      const response = await fetch('/djangoapp/register', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(form)});
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || 'Registration failed');
      setMessage('Registration successful. You can now log in.');
      setForm({userName:'', firstName:'', lastName:'', email:'', password:''});
    } catch (err) { setError(true); setMessage(err.message); }
  };
  return <><Header/><main className="register_container"><h1 className="header">Register</h1><form onSubmit={submit} className="inputs">
    {[['userName','Username','text'],['firstName','First Name','text'],['lastName','Last Name','text'],['email','Email','email'],['password','Password','password']].map(([name,label,type]) => <label className="input" key={name}><span>{label}</span><input className="input_field" name={name} type={type} value={form[name]} onChange={update} required autoComplete={name==='password'?'new-password':'on'}/></label>)}
    <div className="submit_panel"><button className="submit" type="submit">Register</button></div>
    {message && <p role="status" style={{color:error?'#a00':'#075'}}>{message}</p>}
    <a href="/login">Already registered? Login</a>
  </form></main></>;
}
