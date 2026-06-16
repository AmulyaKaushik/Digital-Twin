"use client";

import { createContext, useContext } from "react";

type AuthContextValue = {
  userId: string | null;
  accessToken: string | null;
  isAuthenticated: boolean;
};

const AuthContext = createContext<AuthContextValue>({
  userId: null,
  accessToken: null,
  isAuthenticated: false,
});

export function AuthProvider({ children }: { children: React.ReactNode }) {
  return <AuthContext.Provider value={{ userId: null, accessToken: null, isAuthenticated: false }}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}
