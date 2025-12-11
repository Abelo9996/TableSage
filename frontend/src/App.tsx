import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Navbar } from './components/Navbar';
import { HomePage } from './pages/HomePage';
import { ProfilePage } from './pages/ProfilePage';
import { CleaningPage } from './pages/CleaningPage';
import { SchemaPage } from './pages/SchemaPage';
import { ModelingPage } from './pages/ModelingPage';
import { ChatPage } from './pages/ChatPage';
import { ROUTES } from './config';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <div className="min-h-screen bg-gray-50">
          <Navbar />
          <Routes>
            <Route path={ROUTES.HOME} element={<HomePage />} />
            <Route path={ROUTES.PROFILE} element={<ProfilePage />} />
            <Route path={ROUTES.CLEANING} element={<CleaningPage />} />
            <Route path={ROUTES.SCHEMA} element={<SchemaPage />} />
            <Route path={ROUTES.MODELING} element={<ModelingPage />} />
            <Route path={ROUTES.CHAT} element={<ChatPage />} />
          </Routes>
        </div>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;
