import Register from './components/Register/Register';
import Login from './components/Login/Login';
import { Routes, Route, Navigate } from 'react-router-dom';
function App() { return <Routes><Route path="/" element={<Navigate to="/register" replace/>}/><Route path="/register" element={<Register/>}/><Route path="/login" element={<Login/>}/></Routes>; }
export default App;
