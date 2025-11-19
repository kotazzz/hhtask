import { Link, Outlet } from "react-router";

export default function AdminLayout() {
  return (
    <div className="container mx-auto p-4">
      <h1 className="text-2xl font-bold mb-4 text-gray-900 dark:text-white">Администрирование</h1>
      <nav className="flex gap-4 mb-6 border-b border-gray-200 dark:border-gray-700 pb-2">
        <Link to="/admin/resources" className="hover:underline text-blue-600 dark:text-blue-400">Ресурсы</Link>
        <Link to="/admin/roles" className="hover:underline text-blue-600 dark:text-blue-400">Роли</Link>
        <Link to="/admin/permissions" className="hover:underline text-blue-600 dark:text-blue-400">Права доступа</Link>
        <Link to="/admin/users" className="hover:underline text-blue-600 dark:text-blue-400">Пользователи</Link>
      </nav>
      <div className="bg-white dark:bg-gray-900 p-4 rounded shadow border border-gray-200 dark:border-gray-800">
        <Outlet />
      </div>
    </div>
  );
}
