import { useEffect, useState } from "react";
import api from "~/lib/axios";
import type { ListResponse, Permission } from "~/types/admin";

export default function PermissionsList() {
  const [data, setData] = useState<ListResponse<Permission> | null>(null);
  const [error, setError] = useState<string>("");

  useEffect(() => {
    api.get<ListResponse<Permission>>("/permissions")
      .then((res) => setData(res.data))
      .catch((err) => setError(err.message));
  }, []);

  if (error) return <div className="text-red-500">Error: {error}</div>;
  if (!data) return <div>Loading...</div>;

  return (
    <div>
      <h2 className="text-xl font-semibold mb-4">Permissions</h2>
      <table className="min-w-full border-collapse border border-gray-200">
        <thead>
          <tr className="bg-gray-100">
            <th className="border p-2 text-left">ID</th>
            <th className="border p-2 text-left">Role ID</th>
            <th className="border p-2 text-left">Resource ID</th>
            <th className="border p-2 text-left">Actions</th>
          </tr>
        </thead>
        <tbody>
          {data.items.map((item) => (
            <tr key={item.id}>
              <td className="border p-2">{item.id}</td>
              <td className="border p-2">{item.role_id}</td>
              <td className="border p-2">{item.resource_id}</td>
              <td className="border p-2">{item.actions.join(", ")}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
