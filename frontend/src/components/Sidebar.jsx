import React from "react";
import { NavLink, useNavigate } from "react-router-dom";
import { FaHome, FaUpload, FaHistory, FaShieldAlt, FaUser, FaSignOutAlt } from "react-icons/fa";

const MENU = [
  { name: "Dashboard", path: "/dashboard", icon: <FaHome /> },
  { name: "Upload", path: "/upload", icon: <FaUpload /> },
  { name: "History", path: "/history", icon: <FaHistory /> },
  { name: "Checker", path: "/checker", icon: <FaShieldAlt /> },
  { name: "Profile", path: "/profile", icon: <FaUser /> },
];

export default function Sidebar() {
  const navigate = useNavigate();

  const logout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("name");
    navigate("/");
  };

  return (
    <nav className="bg-gray-900 text-white flex md:flex-col md:w-60 md:min-h-screen p-3 md:p-4 gap-1 overflow-x-auto">
      <h1 className="hidden md:block text-2xl font-bold mb-6">MedSafe <span className="text-blue-400">AI</span></h1>
      {MENU.map((item) => (
        <NavLink
          key={item.path}
          to={item.path}
          className={({ isActive }) =>
            `flex items-center gap-3 px-3 py-2 rounded whitespace-nowrap ${
              isActive ? "bg-blue-600" : "hover:bg-gray-700"
            }`
          }
        >
          {item.icon}
          {item.name}
        </NavLink>
      ))}
      <button
        onClick={logout}
        className="md:mt-auto flex items-center gap-3 px-3 py-2 rounded text-red-400 hover:bg-gray-700 whitespace-nowrap"
      >
        <FaSignOutAlt /> Logout
      </button>
    </nav>
  );
}
