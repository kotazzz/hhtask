import { Link, Outlet } from "react-router";

export default function AdminLayout() {
  return (
    <div className="container mx-auto p-4">
      <h1 className="text-2xl font-bold mb-4">Administration</h1>
      <nav className="flex gap-4 mb-6 border-b pb-2">
        <Link to="/admin/resources" className="hover:underline text-blue-600">Resources</Link>
        <Link to="/admin/roles" className="hover:underline text-blue-600">Roles</Link>
        <Link to="/admin/permissions" className="hover:underline text-blue-600">Permissions</Link>
        <Link to="/admin/users" className="hover:underline text-blue-600">Users</Link>
      </nav>
      <div className="bg-white p-4 rounded shadow">
        <Outlet />
      </div>
    </div>
  );
}
