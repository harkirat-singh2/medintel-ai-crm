import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { useSelector } from 'react-redux';
import { Toaster } from 'react-hot-toast';
import type { RootState } from './store';
import { AuthPage } from './pages/AuthPage';
import { AppShell } from './components/AppShell';
import { Dashboard } from './pages/Dashboard';
import { InteractionPage } from './pages/InteractionPage';
import { HCPDetailPage } from './pages/HCPDetailPage';
import { InteractionDetailPage } from './pages/InteractionDetailPage';
import { SearchPage } from './pages/SearchPage';

const PrivateRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const isAuthenticated = useSelector((s: RootState) => s.auth.isAuthenticated);
  return isAuthenticated ? <>{children}</> : <Navigate to="/login" replace />;
};

export const App: React.FC = () => (
  <BrowserRouter>
    <Toaster
      position="top-right"
      toastOptions={{
        className: 'text-sm font-medium',
        style: { borderRadius: '12px', padding: '12px 16px' },
        success: { duration: 3000 },
        error: { duration: 4000 },
      }}
    />
    <Routes>
      <Route path="/login" element={<AuthPage />} />
      <Route
        path="/*"
        element={
          <PrivateRoute>
            <AppShell>
              <Routes>
                <Route path="/" element={<Dashboard />} />
                <Route path="/log" element={<InteractionPage />} />
                <Route path="/search" element={<SearchPage />} />
                <Route path="/hcps/:hcpId" element={<HCPDetailPage />} />
                <Route path="/interactions/:interactionId" element={<InteractionDetailPage />} />
                <Route path="*" element={<Navigate to="/" replace />} />
              </Routes>
            </AppShell>
          </PrivateRoute>
        }
      />
    </Routes>
  </BrowserRouter>
);

export default App;
