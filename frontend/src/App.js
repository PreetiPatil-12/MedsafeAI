import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
import Upload from "./pages/Upload";
import History from "./pages/History";
import Checker from "./pages/Checker";
import Profile from "./pages/Profile";

const isLoggedIn = () => !!localStorage.getItem("token");

function Private({ children }) {
  return isLoggedIn() ? children : <Navigate to="/" replace />;
}

function Public({ children }) {
  return isLoggedIn() ? <Navigate to="/dashboard" replace /> : children;
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Public><Login /></Public>} />
        <Route path="/register" element={<Public><Register /></Public>} />
        <Route path="/dashboard" element={<Private><Dashboard /></Private>} />
        <Route path="/upload" element={<Private><Upload /></Private>} />
        <Route path="/history" element={<Private><History /></Private>} />
        <Route path="/checker" element={<Private><Checker /></Private>} />
        <Route path="/profile" element={<Private><Profile /></Private>} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
