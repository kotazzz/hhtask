import { useEffect, useState } from "react";
import { CrudPage } from "~/components/admin/Crud";
import { PermissionBadges, type PermissionDefinition } from "~/components/admin/PermissionBadges";
import { PermissionEditor } from "~/components/admin/PermissionEditor";
import api from "~/lib/axios";
import type { ListResponse, Permission, Resource, Role } from "~/types/admin";

interface PermissionActionsResponse {
  actions: Array<{
    value: number;
    label: string;
    key: string;
  }>;
}

export default function PermissionsList() {
  const [roles, setRoles] = useState<Role[]>([]);
  const [resources, setResources] = useState<Resource[]>([]);
  const [permissionDefs, setPermissionDefs] = useState<PermissionDefinition[]>([]);

  useEffect(() => {
    api.get<ListResponse<Role>>("/roles").then((res) => setRoles(res.data.items));
    api.get<ListResponse<Resource>>("/resources").then((res) => setResources(res.data.items));
    api.get<PermissionActionsResponse>("/permissions/actions").then((res) => {
      const defs = res.data.actions.map((a) => ({
        value: a.value,
        label: a.label,
        color: a.key === "READ" ? "#3b82f6" : a.key === "WRITE" ? "#10b981" : "#ef4444",
      }));
      setPermissionDefs(defs);
    });
  }, []);

  return (
    <CrudPage<Permission>
      title="Управление правами"
      apiPath="/permissions"
      columns={[
        { key: "id", label: "ID" },
        { 
          key: "role_id", 
          label: "Роль", 
          render: (p) => roles.find(r => r.id === p.role_id)?.name || p.role_id 
        },
        { 
          key: "resource_id", 
          label: "Ресурс", 
          render: (p) => resources.find(r => r.id === p.resource_id)?.name || p.resource_id 
        },
        { 
          key: "actions", 
          label: "Права", 
          render: (p) => <PermissionBadges value={p.actions} permissions={permissionDefs} />
        },
      ]}
      fields={[
        { 
          key: "role_id", 
          label: "Роль", 
          type: "select", 
          required: true,
          options: roles.map(r => ({ label: r.name, value: r.id }))
        },
        { 
          key: "resource_id", 
          label: "Ресурс", 
          type: "select", 
          required: true,
          options: resources.map(r => ({ label: r.name, value: r.id }))
        },
        { 
          key: "actions", 
          label: "Права доступа", 
          type: "custom",
          required: true,
          render: (value, onChange) => (
            <PermissionEditor 
              value={typeof value === 'number' ? value : 0} 
              onChange={onChange}
              permissions={permissionDefs}
            />
          )
        },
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
