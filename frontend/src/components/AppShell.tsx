import React from 'react';
import { Sidebar } from './Sidebar';

interface Props {
  children: React.ReactNode;
}

export const AppShell: React.FC<Props> = ({ children }) => (
  <div className="flex h-screen overflow-hidden bg-slate-50 dark:bg-dark-950 text-slate-900 dark:text-slate-100 transition-colors duration-200">
    <Sidebar />
    <main className="flex-1 flex flex-col h-full overflow-hidden">{children}</main>
  </div>
);
