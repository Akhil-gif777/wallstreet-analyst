import { createRoot } from "react-dom/client";
import { QueryProvider } from "./providers/QueryProvider.tsx";
import { Toaster } from 'sonner';
import App from "./App.tsx";
import "./index.css";

createRoot(document.getElementById("root")!).render(
  <QueryProvider>
    <App />
    <Toaster position="top-right" richColors />
  </QueryProvider>
);
  