import { useEffect, useState } from "react";
import { CrudPage } from "~/components/admin/Crud";
import api from "~/lib/axios";
import type { ListResponse, Role, UserAdmin } from "~/types/admin";

export default function UsersList() {
  const [roles, setRoles] = useState<Role[]>([]);

  useEffect(() => {
    api.get<ListResponse<Role>>("/roles").then((res) => setRoles(res.data.items));
  }, []);

  return (
    <CrudPage<UserAdmin>
      title="Пользователи"
      apiPath="/users"
      columns={[
        { key: "id", label: "ID" },
        { key: "username", label: "Имя пользователя" },
        { key: "email", label: "Email" },
        { key: "role_name", label: "Роль" },
        { key: "is_active", label: "Активен", render: (u) => u.is_active ? "Да" : "Нет" },
      ]}
      fields={[
        { key: "username", label: "Имя пользователя", type: "text", required: true },
        { key: "email", label: "Email", type: "email", required: true },
        { key: "password", label: "Пароль", type: "password", requiredOnCreate: true },
        { 
          key: "role_id", 
          label: "Роль", 
          type: "select", 
          required: true,
          options: roles.map(r => ({ label: r.name, value: r.id }))
        },
        { key: "is_active", label: "Активен", type: "checkbox" },
      ]}
      transformPayload={(data) => ({
        ...data,
        role_id: Number(data.role_id),
      })}
    />
  );
}
