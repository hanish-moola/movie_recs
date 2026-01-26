import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { AuthProvider } from "./context/AuthContext";
import { FavoritesProvider } from "./context/FavoritesContext";
import { RatingsProvider } from "./context/RatingsContext";
import { WatchlistProvider } from "./context/WatchlistContext";
import { AnalyticsProvider } from "./context/AnalyticsContext";
import App from "./App";
import "./styles.css";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false
    }
  }
});

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <AuthProvider>
          <AnalyticsProvider>
            <FavoritesProvider>
              <RatingsProvider>
                <WatchlistProvider>
                  <App />
                </WatchlistProvider>
              </RatingsProvider>
            </FavoritesProvider>
          </AnalyticsProvider>
        </AuthProvider>
      </BrowserRouter>
    </QueryClientProvider>
  </React.StrictMode>
);
