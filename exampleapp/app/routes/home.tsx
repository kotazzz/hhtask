import type { Route } from "./+types/home";
import { Link } from "react-router";

export function meta({}: Route.MetaArgs) {
  return [
    { title: "HHTask — Главная" },
    { name: "description", content: "Минималистичная панель управления в стиле GitHub" },
  ];
}

function Dashboard() {
  return (
    <main className="pt-6">
      <div className="max-w-3xl mx-auto space-y-6">
        <section className="rounded-lg border border-gray-200 dark:border-gray-800 p-6 bg-white dark:bg-gray-900 shadow-sm">
          <h1 className="text-2xl font-semibold">Добро пожаловать в HHTask</h1>
          <p className="text-sm text-gray-600 dark:text-gray-400 mt-2">Чистый минималистичный интерфейс для начала работы.</p>

          <div className="mt-6 flex gap-3">
            <Link to="/profile" className="px-4 py-2 bg-gray-100 dark:bg-gray-800 border rounded text-sm hover:underline">
              Просмотреть профиль
            </Link>
          </div>
        </section>
      </div>
    </main>
  );
}

export default function Home() {
  return <Dashboard />;
}
