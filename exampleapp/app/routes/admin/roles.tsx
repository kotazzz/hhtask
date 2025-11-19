import { CrudPage } from "~/components/admin/Crud";
import type { Role } from "~/types/admin";

export default function RolesList() {
  return (
    <CrudPage<Role>
      title="Roles"
      apiPath="/roles"
      columns={[
        { key: "id", label: "ID" },
        { key: "name", label: "Name" },
        { key: "description", label: "Description" },
      ]}
      fields={[
        { key: "name", label: "Name", type: "text", required: true },
        { key: "description", label: "Description", type: "text" },
      ]}
    />
  );
}
