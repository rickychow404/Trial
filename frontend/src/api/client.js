import axios from "axios";

const api = axios.create({ baseURL: "/api" });

// Portfolios
export const getPortfolios = () => api.get("/portfolios").then((r) => r.data);
export const getPortfolio = (id) => api.get(`/portfolios/${id}`).then((r) => r.data);
export const createPortfolio = (data) => api.post("/portfolios", data).then((r) => r.data);
export const updatePortfolio = (id, data) => api.put(`/portfolios/${id}`, data).then((r) => r.data);
export const deletePortfolio = (id) => api.delete(`/portfolios/${id}`);

// Transactions
export const getTransactions = (portfolioId, ticker) => {
  const params = ticker ? { ticker } : {};
  return api.get(`/portfolios/${portfolioId}/transactions`, { params }).then((r) => r.data);
};
export const addTransaction = (portfolioId, data) =>
  api.post(`/portfolios/${portfolioId}/transactions`, data).then((r) => r.data);
export const deleteTransaction = (txnId) => api.delete(`/transactions/${txnId}`);

// Holdings
export const getHoldings = (portfolioId) =>
  api.get(`/portfolios/${portfolioId}/holdings`).then((r) => r.data);

// Market
export const getQuote = (ticker) => api.get(`/market/quote/${ticker}`).then((r) => r.data);
export const getBatchQuotes = (tickers) =>
  api.get("/market/batch", { params: { tickers: tickers.join(",") } }).then((r) => r.data);
export const getHistory = (ticker, period = "1y", interval = "1d") =>
  api.get(`/market/history/${ticker}`, { params: { period, interval } }).then((r) => r.data);

// Analytics
export const getAnalytics = (portfolioId) =>
  api.get(`/portfolios/${portfolioId}/analytics`).then((r) => r.data);
export const getPerformance = (portfolioId, period = "1y") =>
  api.get(`/portfolios/${portfolioId}/performance`, { params: { period } }).then((r) => r.data);

// Rebalancing
export const getTargetRebalance = (portfolioId, targets) =>
  api.get(`/portfolios/${portfolioId}/rebalance/target`, { params: { targets } }).then((r) => r.data);
export const getMPTRebalance = (portfolioId, riskTolerance = "medium") =>
  api
    .get(`/portfolios/${portfolioId}/rebalance/optimize`, { params: { risk_tolerance: riskTolerance } })
    .then((r) => r.data);

// Reports
export const generateReport = (portfolioId, email = false) =>
  api.post("/reports/news-pdf", null, { params: { portfolio_id: portfolioId, email } }).then((r) => r.data);
export const getReports = () => api.get("/reports").then((r) => r.data);
export const getReportDownloadUrl = (reportId) => `/api/reports/${reportId}/download`;
