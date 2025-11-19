
import React from 'react';
import { useLocalAuth } from '@/hooks/useLocalAuth';
import AuthenticatedNavbar from './AuthenticatedNavbar';
import PublicNavbar from './PublicNavbar';
import { SidebarTrigger } from "@/components/ui/sidebar";

const Navbar = () => {
  const { user } = useLocalAuth();

  return (
    <div className="h-16 border-b bg-white flex items-center px-4 sticky top-0 z-40">
      <SidebarTrigger className="mr-4" />
      {user ? <AuthenticatedNavbar /> : <PublicNavbar />}
    </div>
  );
};

export default Navbar;
