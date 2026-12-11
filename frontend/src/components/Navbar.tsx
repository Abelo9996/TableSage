import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Home, BarChart2, Wrench, Brain, MessageSquare, Database } from 'lucide-react';
import { ROUTES } from '@/config';

export const Navbar: React.FC = () => {
  const location = useLocation();

  const navItems = [
    { path: ROUTES.HOME, label: 'Home', icon: Home },
    { path: ROUTES.PROFILE, label: 'Profile', icon: BarChart2 },
    { path: ROUTES.CLEANING, label: 'Cleaning', icon: Wrench },
    { path: ROUTES.SCHEMA, label: 'Schema', icon: Database },
    { path: ROUTES.MODELING, label: 'Modeling', icon: Brain },
    { path: ROUTES.CHAT, label: 'Chat', icon: MessageSquare },
  ];

  return (
    <nav className="bg-white shadow-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col items-start gap-2 py-3 md:flex-row md:items-center md:justify-between md:min-h-16">
          <div className="flex items-center">
            <Link to="/" className="flex items-center space-x-2">
              <div className="text-2xl">🧙‍♂️</div>
              <span className="text-xl font-bold text-gray-900">TableSage</span>
            </Link>
          </div>

          <div className="flex flex-wrap gap-1 lg:gap-3">
            {navItems.map(({ path, label, icon: Icon }) => {
              const isActive = location.pathname === path;
              return (
                <Link
                  key={path}
                  to={path}
                  aria-current={isActive ? 'page' : undefined}
                  className={`flex items-center space-x-1 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                    isActive
                      ? 'bg-primary-100 text-primary-700'
                      : 'text-gray-700 hover:bg-gray-100'
                  }`}
                >
                  <Icon className="h-4 w-4" />
                  <span>{label}</span>
                </Link>
              );
            })}
          </div>
        </div>
      </div>
    </nav>
  );
};
