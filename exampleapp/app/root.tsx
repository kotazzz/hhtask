import {
  isRouteErrorResponse,
  Links,
  Meta,
  Outlet,
  Scripts,
  ScrollRestoration,
  Link,
} from "react-router";

import type { Route } from "./+types/root";
import { AuthProvider, useAuth } from "./context/AuthContext";
import "./app.css";

export const links: Route.LinksFunction = () => [
  { rel: "preconnect", href: "https://fonts.googleapis.com" },
  {
    rel: "preconnect",
    href: "https://fonts.gstatic.com",
    crossOrigin: "anonymous",
  },
  {
    rel: "stylesheet",
    href: "https://fonts.googleapis.com/css2?family=Inter:ital,opsz,wght@0,14..32,100..900;1,14..32,100..900&display=swap",
  },
];

function Navigation() {
  const { isAuthenticated, user } = useAuth();

  return (
    <nav>
      <ul className="flex items-center gap-4">
        <li>
          <Link to="/" className="text-sm text-gray-700 dark:text-gray-300 hover:underline">
            Главная
          </Link>
        </li>
        {isAuthenticated ? (
          <>
            <li>
              <Link to="/resources" className="text-sm text-gray-700 dark:text-gray-300 hover:underline">
                Мои ресурсы
              </Link>
            </li>
            {user?.role === "SuperAdmin" && (
              <li>
                <Link to="/admin/resources" className="text-sm text-gray-700 dark:text-gray-300 hover:underline font-semibold">
                  Admin
                </Link>
              </li>
            )}
            <li>
              <Link to="/profile" className="text-sm text-gray-700 dark:text-gray-300 hover:underline">
                Профиль
              </Link>
            </li>
            <li className="text-sm text-gray-500 dark:text-gray-400">
              {user?.email}
            </li>
          </>
        ) : (
          <>
            <li>
              <Link to="/login" className="text-sm text-gray-700 dark:text-gray-300 hover:underline">
                Вход
              </Link>
            </li>
            <li>
              <Link to="/register" className="text-sm bg-blue-600 text-white px-3 py-1 rounded-md hover:bg-blue-700">
                Регистрация
              </Link>
            </li>
          </>
        )}
      </ul>
    </nav>
  );
}

export function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <head>
        <meta charSet="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <Meta />
        <Links />
      </head>
      <body>
        <AuthProvider>
          <div className="min-h-screen bg-white dark:bg-gray-950 text-gray-800 dark:text-gray-100 font-sans">
            <header className="border-b border-gray-200 dark:border-gray-800 bg-white/60 dark:bg-gray-900/60 backdrop-blur sticky top-0 z-40">
              <div className="container mx-auto px-4 py-3 flex items-center justify-between gap-4">
                <div className="flex items-center gap-3">
                  <Link to="/" className="text-lg font-semibold hover:underline">
                    HHTask
                  </Link>
                  <span className="text-sm text-gray-500 dark:text-gray-400">• минимализм</span>
                </div>
                <Navigation />
              </div>
            </header>
            <main className="container mx-auto p-4">{children}</main>
          </div>
        </AuthProvider>
        <ScrollRestoration />
        <Scripts />
      </body>
    </html>
  );
}

export default function App() {
  return <Outlet />;
}

export function ErrorBoundary({ error }: Route.ErrorBoundaryProps) {
  let message = "Упс!";
  let details = "Произошла непредвиденная ошибка.";
  let stack: string | undefined;

  if (isRouteErrorResponse(error)) {
    message = error.status === 404 ? "404" : "Ошибка";
    details =
      error.status === 404
        ? "Запрашиваемая страница не найдена."
        : error.statusText || details;
  } else if (import.meta.env.DEV && error && error instanceof Error) {
    details = error.message;
    stack = error.stack;
  }

  return (
    <main className="pt-16 p-4 container mx-auto">
      <h1>{message}</h1>
      <p>{details}</p>
      {stack && (
        <pre className="w-full p-4 overflow-x-auto">
          <code>{stack}</code>
        </pre>
      )}
    </main>
  );
}
