import { Routes, Route } from "react-router-dom";
import { useTheme } from "./hooks/useTheme";
import Layout from "./components/Layout";
import Dashboard from "./pages/Dashboard";
import PortfolioDetail from "./pages/PortfolioDetail";
import Transactions from "./pages/Transactions";
import Analytics from "./pages/Analytics";
import Rebalancing from "./pages/Rebalancing";
import Reports from "./pages/Reports";

export default function App() {
  const { theme, toggleTheme } = useTheme();

  return (
    <Routes>
      <Route element={<Layout theme={theme} toggleTheme={toggleTheme} />}>
        <Route path="/" element={<Dashboard />} />
        <Route path="/portfolio/:id" element={<PortfolioDetail />} />
        <Route path="/portfolio/:id/transactions" element={<Transactions />} />
        <Route path="/portfolio/:id/analytics" element={<Analytics />} />
        <Route path="/portfolio/:id/rebalance" element={<Rebalancing />} />
        <Route path="/reports" element={<Reports />} />
      </Route>
    </Routes>
  );
}
