import { useEffect, useState } from "react";
import { CrudPage } from "~/components/admin/Crud";
import api from "~/lib/axios";
import type { ListResponse, Permission, Resource, Role } from "~/types/admin";

export default function PermissionsList() {
  const [roles, setRoles] = useState<Role[]>([]);
  const [resources, setResources] = useState<Resource[]>([]);

  useEffect(() => {
    api.get<ListResponse<Role>>("/roles").then((res) => setRoles(res.data.items));
    api.get<ListResponse<Resource>>("/resources").then((res) => setResources(res.data.items));
  }, []);

  return (
    <CrudPage<Permission>
      title="Permissions"
      apiPath="/permissions"
      columns={[
        { key: "id", label: "ID" },
        { key: "role_id", label: "Role", render: (p) => roles.find(r => r.id === p.role_id)?.name || p.role_id },
        { key: "resource_id", label: "Resource", render: (p) => resources.find(r => r.id === p.resource_id)?.name || p.resource_id },
        { key: "actions", label: "Actions", render: (p) => Array.isArray(p.actions) ? p.actions.join(", ") : p.actions },
      ]}
      fields={[
        { 
          key: "role_id", 
          label: "Role", 
          type: "select", 
          required: true,
          options: roles.map(r => ({ label: r.name, value: r.id }))
        },
        { 
          key: "resource_id", 
          label: "Resource", 
          type: "select", 
          required: true,
          options: resources.map(r => ({ label: r.name, value: r.id }))
        },
        { key: "actions", label: "Actions (Int Mask)", type: "number", required: true },
      ]}
      transformPayload={(data) => ({
        ...data,
        role_id: Number(data.role_id),
        resource_id: Number(data.resource_id),
        actions: Number(data.actions),
      })}
    />
  );
}
