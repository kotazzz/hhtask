import { CrudPage } from "~/components/admin/Crud";
import type { Resource } from "~/types/admin";

export default function ResourcesList() {
  return (
    <CrudPage<Resource>
      title="Ресурсы"
      apiPath="/resources"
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
