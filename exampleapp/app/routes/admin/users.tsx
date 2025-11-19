import { useEffect, useState } from "react";
import api from "~/lib/axios";
import type { ListResponse, UserAdmin } from "~/types/admin";

export default function UsersList() {
  const [data, setData] = useState<ListResponse<UserAdmin> | null>(null);
  const [error, setError] = useState<string>("");

  useEffect(() => {
    api.get<ListResponse<UserAdmin>>("/users")
      .then((res) => setData(res.data))
      .catch((err) => setError(err.message));
  }, []);

  if (error) return <div className="text-red-500">Error: {error}</div>;
  if (!data) return <div>Loading...</div>;

  return (
    <div>
      <h2 className="text-xl font-semibold mb-4">Users</h2>
      <table className="min-w-full border-collapse border border-gray-200">
        <thead>
          <tr className="bg-gray-100">
            <th className="border p-2 text-left">ID</th>
            <th className="border p-2 text-left">Username</th>
            <th className="border p-2 text-left">Email</th>
            <th className="border p-2 text-left">Role</th>
            <th className="border p-2 text-left">Active</th>
          </tr>
        </thead>
        <tbody>
          {data.items.map((item) => (
            <tr key={item.id}>
              <td className="border p-2">{item.id}</td>
              <td className="border p-2">{item.username}</td>
              <td className="border p-2">{item.email}</td>
              <td className="border p-2">{item.role_name}</td>
              <td className="border p-2">{item.is_active ? "Yes" : "No"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
