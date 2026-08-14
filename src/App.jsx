import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import Footer from './components/Footer'
import Home from './pages/Home'
import PortfolioPage from './pages/PortfolioPage'
import ProjectDetail from './pages/ProjectDetail'
import FinanzasLogin from './pages/finanzas/FinanzasLogin'
import FinanzasDashboard from './pages/finanzas/FinanzasDashboard'
import ProtectedRoute from './components/finanzas/ProtectedRoute'
import { AuthProvider } from './lib/AuthContext'

function MarketingLayout({ children }) {
  return (
    <>
      <Navbar />
      <main>{children}</main>
      <Footer />
    </>
  )
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<MarketingLayout><Home /></MarketingLayout>} />
          <Route path="/portafolio" element={<MarketingLayout><PortfolioPage /></MarketingLayout>} />
          <Route path="/portafolio/:slug" element={<MarketingLayout><ProjectDetail /></MarketingLayout>} />
          <Route path="/finanzas/login" element={<FinanzasLogin />} />
          <Route
            path="/finanzas"
            element={
              <ProtectedRoute>
                <FinanzasDashboard />
              </ProtectedRoute>
            }
          />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
