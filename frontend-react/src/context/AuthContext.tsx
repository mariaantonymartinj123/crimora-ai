import {
  createContext,
  useContext,
  useMemo,
  useState,
} from "react";

import type { ReactNode } from "react";

type AuthContextType = {
  isAuthenticated: boolean;
  officerName: string;
  login: (
    username: string,
    password: string,
  ) => boolean;
  logout: () => void;
};

const AuthContext =
  createContext<AuthContextType | undefined>(
    undefined,
  );

const STORAGE_KEY =
  "crimora-authenticated";

const VALID_USERNAME = "admin";
const VALID_PASSWORD = "Crimora@2026";

export function AuthProvider({
  children,
}: {
  children: ReactNode;
}) {
  const [isAuthenticated, setAuthenticated] =
    useState(
      localStorage.getItem(STORAGE_KEY)
        === "true",
    );

  const value = useMemo<AuthContextType>(
    () => ({
      isAuthenticated,

      officerName: "Admin Officer",

      login: (
        username: string,
        password: string,
      ) => {
        const valid =
          username.trim() ===
            VALID_USERNAME &&
          password === VALID_PASSWORD;

        if (valid) {
          localStorage.setItem(
            STORAGE_KEY,
            "true",
          );

          setAuthenticated(true);
        }

        return valid;
      },

      logout: () => {
        localStorage.removeItem(
          STORAGE_KEY,
        );

        setAuthenticated(false);
      },
    }),
    [isAuthenticated],
  );

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context =
    useContext(AuthContext);

  if (!context) {
    throw new Error(
      "useAuth must be used inside AuthProvider.",
    );
  }

  return context;
}