import { CrudPage } from "~/components/admin/Crud";
import type { Role } from "~/types/admin";

export default function RolesList() {
  return (
    <CrudPage<Role>
      title="Роли"
      apiPath="/roles"
      columns={[
        { key: "id", label: "ID" },
        { key: "name", label: "Название" },
        { key: "description", label: "Описание" },
      ]}
      fields={[
        { key: "name", label: "Название", type: "text", required: true },
        { key: "description", label: "Описание", type: "text" },
      ]}
    />
  );
}
