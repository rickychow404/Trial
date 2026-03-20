import { Outlet } from "react-router-dom";
import Navbar from "./Navbar";

export default function Layout({ theme, toggleTheme }) {
  return (
    <div className="min-h-screen">
      <Navbar theme={theme} toggleTheme={toggleTheme} />
      <main className="max-w-7xl mx-auto px-6 py-8">
        <Outlet />
      </main>
    </div>
  );
}
